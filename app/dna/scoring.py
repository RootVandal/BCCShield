"""BCC Fraud DNA — the aggregator that brings the two layers into one picture.

- «Почерк» (app/dna/handwriting.py): how the client is acting right now vs their own norm — operation-level,
  victim protection. Re-exported here as `assess` so the risk engine and the old /dna behaviour keep working.
- «Денежный след» (app/dna/money_trail.py): where the client's money comes from and goes — account-level, is the
  account used as a drop / transit / organiser.

The two indices are NOT merged into one number: they are different risks. Their combination gives a likely role
(обычный клиент / возможная жертва / возможный дроп / возможный организатор). The result is always an explained
risk estimate with links to concrete operations — never a verdict "мошенник". Freezing and signalling the Antifraud
Centre is the analyst's decision (a button), not the model's.
"""
import re
from datetime import datetime

from sqlalchemy.orm import Session

from app.dna import money_trail
from app.dna import profile as dna_profile
from app.dna.handwriting import assess  # noqa: F401  (re-export: engine + old /dna use dna.scoring.assess)
from app.models import Account, Client, Transfer

# role thresholds on each layer's 0..100 index
HW_HIGH = 55      # handwriting: likely not the client / under pressure
MT_HIGH = 55      # money trail: likely used in a scheme
MT_MED = 35


def role(hw_index: int | None, mt_index: int, mt_role_hint: str | None = None) -> dict:
    """Likely role from the combination of the two layers. Returns {code, ru, kk, why}."""
    hw = hw_index or 0
    hw_hot, mt_hot = hw >= HW_HIGH, mt_index >= MT_HIGH
    if mt_role_hint == "organizer" and mt_hot:
        code = "organizer"
    elif hw_hot and mt_hot:
        code = "rented_card"          # not the usual client AND the account behaves like a scheme hub
    elif mt_hot:
        code = "drop"                 # normal handwriting but the money flows like a drop
    elif hw_hot:
        code = "victim"               # acting unlike themselves / under pressure, money flow still normal
    elif mt_index >= MT_MED:
        code = "watch"
    else:
        code = "normal"
    labels = {
        "normal": ("Обычный клиент", "Әдеттегі клиент", "оба слоя в норме"),
        "watch": ("Под наблюдением", "Бақылауда", "денежный след выше обычного, но не критичен"),
        "victim": ("Возможная жертва", "Ықтимал құрбан", "действует не как обычно / под давлением, денежный след нормальный"),
        "drop": ("Возможный дроп", "Ықтимал дроп", "почерк обычный, но деньги идут как через дроп-счёт"),
        "rented_card": ("Возможно, карта арендована/продана", "Карта жалға/сатылған болуы мүмкін",
                        "чужой почерк и денежный след как у схемы одновременно"),
        "organizer": ("Возможный организатор", "Ықтимал ұйымдастырушы", "получает от нескольких дропов, центр сети"),
    }
    ru, kk, why = labels[code]
    return {"code": code, "ru": ru, "kk": kk, "why": why}


def fraud_dna(db: Session, client: Client, *, last_transfer: Transfer | None = None, ai: dict | None = None) -> dict:
    """The unified Fraud DNA card for one client: both layers, the likely role and (optionally) the AI opinion."""
    prof = dna_profile.as_dict(db, dna_profile.get(db, client.id))
    # handwriting index: the DNA of the client's latest real operation, if any
    hw = (last_transfer.context or {}).get("dna") if last_transfer else None
    hw_index = hw.get("index") if hw else None
    mt = money_trail.assess(db, client)
    r = role(hw_index, mt["index"], mt.get("role_hint"))
    acc = account_of(db, client.id)
    return {
        "client_id": client.id, "name": client.name, "age": client.age,
        "account_id": acc.id if acc else None,
        "handwriting_index": hw_index, "handwriting": hw,
        "money_trail_index": mt["index"], "money_trail_level": mt["level"], "money_trail": mt,
        "role": r, "profile": prof, "ai": ai,
    }


def account_of(db: Session, client_id: int) -> Account | None:
    return db.query(Account).filter_by(client_id=client_id).first()


def recipient_rating(db: Session, acc: Account | None) -> dict:
    """Safety rating of a transfer destination, shown to the sender before sending. For a BCC client it uses the
    money-trail index; for a known external card, the drop-graph risk. It is a protective signal about the ACCOUNT
    (level + risk number + short reason), not a dump of someone's private transactions.

    level: safe (< 40) / caution (40–69) / danger (>= 70 or flagged) / unknown (never seen before).
    """
    if acc is None:
        return {"known": False, "level": "unknown", "score": None, "is_client": False,
                "ru": "Счёт ещё не встречался банку — проверить нечего", "kk": "Шот банкке әлі кездеспеген"}
    fl = acc.flags or {}
    if acc.client_id:
        mt = money_trail.assess(db, db.get(Client, acc.client_id))
        score, role_code = mt["index"], (mt.get("role_hint") or "")
        reasons = [r["ru"] for r in mt["reasons"][:1]]
        signs = [{"ru": r["ru"], "kk": r["kk"]} for r in mt["reasons"][:3]]
    else:
        score = round(acc.risk_score)
        role_code = ""
        reasons = (acc.features or {}).get("reasons", [])[:1]
        # graph reasons are Russian-only strings ending with their contribution, e.g. «… (+25)»
        signs = [{"ru": re.sub(r"\s*\(\+\d+\)$", "", r), "kk": re.sub(r"\s*\(\+\d+\)$", "", r)}
                 for r in (acc.features or {}).get("reasons", [])[:3]]
    hard = fl.get("antifraud") or fl.get("frozen") or fl.get("confirmed_drop")
    level = "danger" if hard or score >= 70 else "caution" if score >= 40 else "safe"
    if fl.get("antifraud"):
        ru = kk = "Счёт в базе Национального Антифрод-центра — не переводите"
        kk = "Шот Ұлттық Антифрод-орталығының базасында — аудармаңыз"
    elif fl.get("confirmed_drop"):
        ru, kk = "Переводы на этот счёт уже отклоняла семья другого клиента", "Бұл шотқа аударымды басқа клиенттің отбасы қабылдамаған"
    elif level == "danger":
        ru, kk = "Высокий риск: счёт используется как дроп/транзит", "Жоғары қауіп: шот дроп/транзит ретінде қолданылады"
    elif level == "caution":
        ru, kk = (reasons[0] if reasons else "Банк проверяет этот счёт"), "Банк бұл шотты тексеруде"
    else:
        ru, kk = "Обычный получатель — ничего подозрительного", "Әдеттегі алушы — күдікті ештеңе жоқ"
    # the «digital profile» card on the transfer screen: how long the bank has known the account and up to three
    # signs behind the rating. Signs are shown only when the rating is not «safe», so an ordinary recipient's
    # profile says nothing about their money.
    known_days = max(0, (datetime.now() - acc.opened_at).days) if acc.opened_at else None
    return {"known": True, "level": level, "score": score, "is_client": bool(acc.client_id),
            "external": bool(acc.is_external), "bank": acc.bank, "card": acc.card_mask, "role": role_code,
            "ru": ru, "kk": kk, "known_days": known_days, "flagged": bool(hard),
            "signs": signs if level != "safe" else []}
