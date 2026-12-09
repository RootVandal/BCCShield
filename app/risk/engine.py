from datetime import datetime

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.dna import profile as dna_profile
from app.dna import scoring as dna_scoring
from app.models import Account, AntifraudSignal, CallSession, Client, Loan, Transfer
from app.risk.rules import RULES, Ctx

LOW_MAX, MEDIUM_MAX = 40, 70


def level_of(score: float) -> str:
    return "low" if score < LOW_MAX else "medium" if score <= MEDIUM_MAX else "high"


def build_ctx(db: Session, client: Client, from_acc: Account, to_acc: Account, amount: float,
              behavior: dict | None = None, now: datetime | None = None, kind: str = "transfer") -> Ctx:
    now = now or datetime.now()
    behavior = behavior or {}
    call = (db.query(CallSession).filter_by(client_id=client.id, status="active")
            .order_by(CallSession.started_at.desc()).first())
    loan = (db.query(Loan).filter_by(client_id=client.id, status="approved")  # money actually received
            .order_by(Loan.created_at.desc()).first())
    hist = db.query(Transfer).filter(Transfer.from_account_id == from_acc.id, Transfer.status == "completed").all()
    known = any(t.to_account_id == to_acc.id for t in hist) or db.query(Transfer).filter(
        Transfer.from_account_id == to_acc.id, Transfer.to_account_id == from_acc.id).first() is not None
    has_signal = kind == "transfer" and db.query(AntifraudSignal).filter_by(account_id=to_acc.id,
                                                                             direction="in").first() is not None
    dna = assess_dna(db, client, to_acc, amount, behavior, known, kind, now)
    recipient_trail = None
    if kind == "transfer" and to_acc.client_id and to_acc.client_id != client.id:
        rc = db.get(Client, to_acc.client_id)
        if rc:
            from app.dna import money_trail
            recipient_trail = money_trail.assess(db, rc)["index"]
    return Ctx(client=client, amount=amount, recipient=to_acc, now=now, call=call, loan=loan,
               history=[t.amount for t in hist], known_recipient=known, has_signal=has_signal,
               pasted=bool(behavior.get("pasted")), fill_seconds=behavior.get("fill_seconds"), kind=kind,
               telecom=telecom_active(client, now), call_scheme=call_scheme(call),
               dna=dna, has_profile=dna["enough_history"],
               device_id=behavior.get("device_id") or client.device_id, screens=behavior.get("screens") or [],
               recipient_trail=recipient_trail)


def assess_dna(db: Session, client: Client, to_acc: Account, amount: float, behavior: dict,
               known_recipient: bool, kind: str, now: datetime) -> dict:
    """BCC Fraud DNA: score this operation against the client's behaviour profile (device/time/amount/…)."""
    prof = dna_profile.as_dict(db, dna_profile.get(db, client.id))
    device_id = behavior.get("device_id") or client.device_id
    hour = behavior.get("hour")
    if hour is None:
        hour = client.session_hour if client.session_hour is not None else now.hour
    screens = behavior.get("screens") or []
    return dna_scoring.assess(
        prof, amount=amount, device_id=device_id, device_name=behavior.get("device_name"),
        known_recipient=known_recipient, recipient_bank=to_acc.bank, recipient_external=bool(to_acc.is_external),
        hour=int(hour), fill_seconds=behavior.get("fill_seconds"), pasted=bool(behavior.get("pasted")),
        path=">".join(screens) if screens else None, kind=kind, first_name=(client.name or "клиента").split()[0])


def telecom_active(client: Client, now: datetime | None = None) -> bool:
    return bool(client.telecom_alert_until and client.telecom_alert_until > (now or datetime.now()))


def call_scheme(call: CallSession | None) -> str | None:
    """Scheme recognised in the live call: LLM verdict if any, else the keyword categories heard so far."""
    if not call or call.risk_score < 0.5:
        return None
    from app.call_guard import analyzer
    verdict = (call.llm_verdict or {}).get("scheme")
    if verdict and verdict != "none":
        return verdict
    st = analyzer._states.get(call.id)
    scheme = analyzer.guess_scheme(st.categories) if st else "other"
    return None if scheme == "none" else scheme


def evaluate(ctx: Ctx) -> dict:
    reasons = []
    for code, rule in RULES.items():
        res = rule(ctx)
        if res:
            pts, ru, kk = res
            reasons.append({"code": code, "points": pts, "ru": ru, "kk": kk})
    score = min(100, sum(r["points"] for r in reasons))
    # BCC Fraud DNA: an independent signal. For transfers it combines with the rule score as independent
    # probabilities — 1 − (1 − a)(1 − b) — the same way the call's context and speech risks combine. Only the
    # device / personal-time / navigation part feeds the score; amount and recipient are already scored by rules.
    dna = ctx.dna or {}
    if ctx.kind == "transfer" and dna.get("enough_history") and dna.get("engine_prob"):
        score = min(100, round(100 * (1 - (1 - score / 100) * (1 - dna["engine_prob"]))))
    if dna.get("enough_history") and dna.get("headline"):
        reasons.append({"code": "dna", "points": round(100 * dna.get("engine_prob", 0)) if ctx.kind == "transfer" else 0,
                        "ru": dna["headline"]["ru"], "kk": dna["headline"]["kk"]})
    if ctx.client.protection_mode == "on":
        reasons.insert(0, {"code": "protection_mode", "points": 0,
                           "ru": "Включён режим защиты после подозрительного звонка",
                           "kk": "Күдікті қоңыраудан кейін қорғау режимі қосулы"})
        score = max(score, 75)
    reasons.sort(key=lambda r: -r["points"])
    context = {
        "call_active": ctx.call is not None,
        "call_risk": round(ctx.call.risk_score, 2) if ctx.call else None,
        "loan_minutes_ago": round((ctx.now - ctx.loan.created_at).total_seconds() / 60, 1) if ctx.loan else None,
        "new_recipient": not ctx.known_recipient,
        "protection_mode": ctx.client.protection_mode,
        "call_scheme": ctx.call_scheme,
        "telecom_signal": ctx.telecom,
        "kind": ctx.kind,
        "pasted": ctx.pasted,
        "fill_seconds": ctx.fill_seconds,
        "dna": ctx.dna,
        "device_id": ctx.device_id,
        "screens": ctx.screens,
    }
    return {"score": score, "level": level_of(score), "reasons": reasons, "context": context}


def escalate_with_answers(assessment: dict, answers: dict) -> dict:
    """Medium-risk questionnaire: any 'yes' raises the level to high."""
    labels = {
        "on_call": ("Клиент подтвердил: сейчас идёт звонок", "Клиент растады: қазір қоңырау жүріп жатыр"),
        "safe_account": ("Клиента просят перевести на «безопасный счёт»", "Клиенттен «қауіпсіз шотқа» аударуды сұрайды"),
        "impersonation": ("Звонящий представился банком/полицией", "Қоңырау шалушы банк/полиция атынан"),
    }
    yes = [k for k, v in (answers or {}).items() if v and k in labels]
    if not yes:
        return assessment
    reasons = [{"code": f"answer_{k}", "points": 15, "ru": labels[k][0], "kk": labels[k][1]} for k in yes]
    score = max(75, min(100, assessment["score"] + 15 * len(yes)))
    return {**assessment, "score": score, "level": "high", "reasons": reasons + assessment["reasons"]}


def resolve_recipient(db: Session, bank: str, card: str | None, phone: str | None) -> Account | None:
    """Read-only lookup of an existing recipient account (never creates one). Used to show the recipient's Fraud
    DNA rating on the transfer screen before anything is sent."""
    bank = (bank or "BCC").strip()
    digits = "".join(ch for ch in (phone or card or "") if ch.isdigit())
    if phone:
        if len(digits) < 10:
            return None
        phone_norm = "+7" + digits[-10:]
        if bank.upper() == "BCC":
            client = db.query(Client).filter(Client.phone == phone_norm).first()
            if client:
                acc = db.query(Account).filter_by(client_id=client.id).first()
                if acc:
                    return acc
        return db.query(Account).filter_by(card_key=f"phone:{phone_norm}").first()
    if len(digits) < 4:
        return None
    return db.query(Account).filter_by(card_key=f"{bank.lower()}:{digits[-4:]}").first()


def find_or_create_recipient(db: Session, bank: str, card: str | None, phone: str | None) -> Account:
    bank = (bank or "BCC").strip()
    if phone:
        digits = "".join(ch for ch in phone if ch.isdigit())
        phone_norm = "+7" + digits[-10:]
        client = db.query(Client).filter(Client.phone == phone_norm).first()
        if client and bank.upper() == "BCC":
            acc = db.query(Account).filter_by(client_id=client.id).first()
            if acc:
                return acc
        key = f"phone:{phone_norm}"
        acc = db.query(Account).filter_by(card_key=key).first()
        if acc:
            return acc
        acc = Account(owner_name=f"Получатель {phone_norm[:5]}•••{phone_norm[-2:]}", bank=bank,
                      card_mask=f"тел. ••{phone_norm[-4:]}", card_key=key, is_external=bank.upper() != "BCC")
    else:
        digits = "".join(ch for ch in (card or "") if ch.isdigit())
        if len(digits) < 4:
            raise ValueError("Укажите номер карты или телефон")
        last4 = digits[-4:]
        key = f"{bank.lower()}:{last4}"
        acc = db.query(Account).filter(or_(Account.card_key == key)).first()
        if acc:
            return acc
        acc = Account(owner_name="Новый получатель", bank=bank, card_mask=f"•• {last4}", card_key=key,
                      is_external=bank.upper() != "BCC")
    db.add(acc)
    db.flush()
    return acc
