"""BCC Fraud DNA — layer «Денежный след» (money trail): where the client's money comes from and goes.

Account-level view: income sources, in/out flows, transit time, turnover vs declared income, and the drop-graph
signals already computed in app/graph/scoring.py (PageRank, Louvain community, links to caught cards). On top of
that a set of explainable scenario rules (classic drop, fast cash-out, smurfing, turnover≫income, rented card, senders-are-victims,
link to caught cards, loan→forward, dormant awakened, circular, generic purposes, organiser) and mitigating rules
for legitimate cases (salary/pension, a sole trader with regular clients, family transfers, a medical/gift
fundraiser, a marketplace seller, a one-off debt return).

The result is an explained 0..100 risk estimate with links to concrete operations — NOT a verdict. Protected
attributes (sex, nationality, language, region) are never inputs; age is used only as income-vs-turnover mismatch.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app import ru
from app.graph.scoring import DROP_THRESHOLD
from app.models import Account, AntifraudSignal, Client, Loan, Transfer

HIGH, MEDIUM = 70, 40


def level_of(score: float) -> str:
    return "low" if score < MEDIUM else "medium" if score < HIGH else "high"


def _tg(x: float) -> str:
    return f"{round(x):,}".replace(",", " ") + " ₸"


@dataclass
class MTCtx:
    db: Session
    client: Client
    acc: Account
    inc: list[Transfer]
    out: list[Transfer]
    senders: dict[int, Account]
    recipients: dict[int, Account]
    loans: list[Loan]
    income: dict = field(default_factory=dict)       # source -> amount
    flows: dict = field(default_factory=dict)         # category -> amount
    now: datetime = field(default_factory=datetime.now)

    @property
    def feats(self) -> dict:
        return self.acc.features or {}

    @property
    def declared_month(self) -> float:
        legit = self.income.get("salary", 0) + self.income.get("pension", 0) + self.income.get("business", 0)
        span = max(1.0, (self.now - min((t.created_at for t in self.inc), default=self.now)).days / 30)
        return legit / span

    @property
    def turnover(self) -> float:
        return sum(t.amount for t in self.out)

    @property
    def in_sum(self) -> float:
        return sum(t.amount for t in self.inc)

    @property
    def distinct_senders(self) -> int:
        return len({t.from_account_id for t in self.inc})

    def ids(self, rows: list[Transfer], n: int = 6) -> list[int]:
        return [t.id for t in sorted(rows, key=lambda t: -t.amount)[:n]]


# ---------- income / flow classification ------------------------------------------------------------
def _income_source(sender: Account, t: Transfer) -> str:
    kind = sender.kind
    if kind == "employer":
        return "pension" if "пенси" in (sender.owner_name or "").lower() else "salary"
    if kind == "merchant":
        return "business"
    if kind == "cash":
        return "cash_in"
    return "individuals"


def _flow_category(dst: Account) -> str:
    if dst.kind == "cash":
        return "cash_out"
    if dst.kind == "merchant":
        return "purchases"
    if dst.is_external:
        return "other_bank"        # card of another bank / P2P / crypto cash-out point
    return "p2p_bcc"


INCOME_RU = {"salary": "Зарплата", "pension": "Пенсия", "business": "Бизнес/эквайринг", "individuals": "Физлица",
             "cash_in": "Внесение наличных", "loans": "Кредиты"}
FLOW_RU = {"cash_out": "Наличные", "purchases": "Покупки", "other_bank": "Карты других банков / P2P", "p2p_bcc": "Переводы физлицам БЦК"}


# ---------- scenario rules (points, ru, kk, refs) ----------------------------------------------------
def classic_drop(c: MTCtx):
    strangers = [t for t in c.inc if (c.acc.id, t.from_account_id) not in c.pairs]
    transit = c.feats.get("transit_ratio", 0) or 0
    avg = (sum(t.amount for t in strangers) / len(strangers)) if strangers else 0
    # drops receive substantial victim sums, not a fundraiser's 10k gifts
    if c.distinct_senders >= 4 and len(strangers) >= 4 and transit >= 0.5 and avg >= 80_000:
        n = len({t.from_account_id for t in strangers})
        pts = 34 + min(8, 2 * max(0, n - 4))  # 4 strangers is the floor; every extra one adds weight, up to 8 senders
        return (pts, f"Классический дроп: {n} незнакомых отправителей, деньги уходят дальше (транзит {round(transit*100)}%)",
                f"Классикалық дроп: {n} бейтаныс жіберуші, ақша әрі қарай кетеді (транзит {round(transit*100)}%)", c.ids(strangers))
    return None


def fast_cashout(c: MTCtx):
    """Money from strangers leaves within minutes: the account holds nothing, it only passes sums on."""
    strangers = [t for t in c.inc if (c.acc.id, t.from_account_id) not in c.pairs]
    dwell = c.feats.get("median_dwell_min")
    transit = c.feats.get("transit_ratio", 0) or 0
    avg = (sum(t.amount for t in strangers) / len(strangers)) if strangers else 0
    if dwell is not None and dwell <= 30 and transit >= 0.8 and len(strangers) >= 3 and avg >= 80_000:
        return (12, f"Быстрый вывод: деньги уходят в среднем через {round(dwell)} мин после поступления",
                f"Жылдам шығару: ақша түскеннен кейін орта есеппен {round(dwell)} минуттан соң кетеді", c.ids(c.out))
    return None


def smurfing(c: MTCtx):
    # cashing money out in small pieces to many different cards/ATMs (not everyday p2p to BCC friends or shops)
    fanout = [t for t in c.out if t.amount <= 150_000 and c.recipients.get(t.to_account_id)
              and (c.recipients[t.to_account_id].kind == "cash"
                   or (c.recipients[t.to_account_id].kind == "person" and c.recipients[t.to_account_id].is_external))]
    if len({t.to_account_id for t in fanout}) >= 6:
        return (18, f"Дробление: мелкие переводы на {len({t.to_account_id for t in fanout})} разных карт/людей",
                f"Бөлшектеу: {len({t.to_account_id for t in fanout})} түрлі картаға/адамға ұсақ аударымдар", c.ids(fanout))
    small_in = [t for t in c.inc if t.amount <= 50_000]
    if len(small_in) >= 8 and c.distinct_senders >= 6:
        return (16, f"Сбор мелкими суммами от {c.distinct_senders} отправителей", f"{c.distinct_senders} жіберушіден ұсақ сомалармен жинау", c.ids(small_in))
    return None


def turnover_vs_income(c: MTCtx):
    decl = c.declared_month
    if c.turnover <= 150_000:
        return None
    # only a mismatch that also looks like pass-through / strangers — an ordinary spender without a seeded salary
    # (keeps money, pays friends and shops) is not flagged
    pass_through = (c.feats.get("transit_ratio", 0) or 0) >= 0.4 or (c.feats.get("stranger_share", 0) or 0) >= 0.5
    if not pass_through:
        return None
    ratio = c.turnover / max(decl, 1)
    if decl < 1 and c.turnover >= 300_000:
        age = f" в {c.client.age} лет" if c.client.age else ""
        return (24, f"Оборот {_tg(c.turnover)} при отсутствии подтверждённого дохода{age}",
                f"Расталған табыссыз {_tg(c.turnover)} айналым", c.ids(c.out))
    if ratio >= 5:
        return (22, f"Оборот в {ratio:.0f} {ru.times(ratio)} больше подтверждённого дохода ({_tg(c.turnover)} против ~{_tg(decl)}/мес)",
                f"Айналым расталған табыстан {ratio:.0f} есе көп", c.ids(c.out))
    return None


def rented_card(c: MTCtx):
    """Tie to the handwriting layer: a device/rhythm unlike the owner while the real owner was inactive."""
    prof = c.hw_profile
    if not prof or prof.get("ops_count", 0) < 3:
        return None
    recent = [t for t in (c.inc + c.out) if (c.now - t.created_at).days <= 3]
    foreign = [t for t in recent if (t.context or {}).get("device_id")
               and not any(d["device_id"] == (t.context or {}).get("device_id") for d in prof.get("devices", []))]
    if foreign and c.turnover >= 300_000:
        return (28, "Признаки аренды/продажи карты: операции с чужого устройства, не как у владельца",
                "Картаны жалға беру/сату белгілері: иесіне ұқсамайтын бөгде құрылғыдан операциялар", [t.id for t in foreign[:6]])
    return None


def senders_are_victims(c: MTCtx):
    victim_tx = [t for t in c.inc if (t.context or {}).get("call_active")
                 or (c.senders.get(t.from_account_id) and (c.senders[t.from_account_id].flags or {}).get("gt_victim"))]
    rejected = c.db.query(Transfer).filter(Transfer.to_account_id == c.acc.id, Transfer.status == "rejected").count()
    if len(victim_tx) >= 2 or rejected:
        n = len({t.from_account_id for t in victim_tx}) or rejected
        return (30, f"Отправители похожи на жертв: у {n} был подозрительный звонок, пауза или отказ семьи",
                f"Жіберушілер құрбанға ұқсайды: {n} адамда күдікті қоңырау немесе отбасының бас тартуы болған", c.ids(victim_tx) or None)
    return None


def linked_to_caught(c: MTCtx):
    # money that came from a card already caught (complaint, Antifraud-centre signal, family refusal),
    # directly or 1-3 steps down the transfer graph. Sending money TO a caught card does not count: victims do that.
    f = c.feats
    direct = [t for t in c.inc if c.senders.get(t.from_account_id)
              and (c.senders[t.from_account_id].features or {}).get("confirmed")]
    if direct or f.get("propagated") or (f.get("from_risky_share", 0) or 0) >= 0.3 or (c.acc.flags or {}).get("antifraud"):
        return (30, "Связь с пойманными картами (Антифрод-центр / отказ семьи) в 1–3 шагах графа переводов",
                "Ауланған карталармен байланыс (Антифрод-орталық / отбасы бас тартуы) граф бойынша 1–3 қадамда", c.ids(direct) or None)
    return None


def loan_then_forward(c: MTCtx):
    """A loan whose money leaves to third parties within a day. The base fact is worth 24; what makes it the
    «встречный кредит» scheme rather than a planned purchase adds weight: it left within two hours, to a card of
    another bank the client never paid before, and the loan is several times the client's confirmed monthly income."""
    for loan in c.loans:
        window = [t for t in c.out if loan.created_at <= t.created_at <= loan.created_at + timedelta(hours=24)
                  and t.amount >= 0.5 * loan.amount
                  and c.recipients.get(t.to_account_id) and c.recipients[t.to_account_id].kind != "merchant"]
        if not window:
            continue
        pts, extra_ru, extra_kk = 24, [], []
        first = min(window, key=lambda t: t.created_at)
        if first.created_at - loan.created_at <= timedelta(hours=2):
            pts += 8
            mins = max(1, round((first.created_at - loan.created_at).total_seconds() / 60))
            extra_ru.append(f"через {mins} мин после выдачи")
            extra_kk.append(f"берілгеннен кейін {mins} минуттан соң")
        new_ext = [t for t in window if c.recipients[t.to_account_id].is_external
                   and not any(o.to_account_id == t.to_account_id and o.created_at < loan.created_at for o in c.out)]
        if new_ext:
            pts += 8
            extra_ru.append("на карту другого банка, куда клиент раньше не переводил")
            extra_kk.append("клиент бұрын аудармаған басқа банк картасына")
        decl = c.declared_month
        if decl >= 1 and loan.amount >= 3 * decl:
            pts += 6
            extra_ru.append(f"кредит в {loan.amount / decl:.0f} {ru.times(loan.amount / decl)} больше месячного дохода")
            extra_kk.append(f"несие айлық табыстан {loan.amount / decl:.0f} есе көп")
        tail_ru = (": " + ", ".join(extra_ru)) if extra_ru else ""
        tail_kk = (": " + ", ".join(extra_kk)) if extra_kk else ""
        return (pts, f"Кредит {_tg(loan.amount)} и сразу перевод третьим лицам{tail_ru}",
                f"Несие {_tg(loan.amount)} және бірден үшінші тұлғаларға аударым{tail_kk}", c.ids(window))
    return None


def dormant_awakened(c: MTCtx):
    # the account is genuinely old AND was used before, went quiet, then burst into activity in the last days
    age = c.feats.get("account_age_days", 0) or 0
    recent = [t for t in (c.inc + c.out) if (c.now - t.created_at).days <= 3]
    older = [t for t in (c.inc + c.out) if (c.now - t.created_at).days > 10]
    quiet = not any(10 >= (c.now - t.created_at).days > 3 for t in (c.inc + c.out))
    if age >= 365 and len(recent) >= 4 and quiet and len(older) <= 2:
        return (16, f"«Спящий» счёт (открыт больше {age // 365} лет назад) резко ожил за последние дни",
                f"«Ұйықтап жатқан» шот ({age // 365} жылдан астам бұрын ашылған) соңғы күндері кенет жанданды", c.ids(recent))
    return None


def circular(c: MTCtx):
    # a true back-and-forth: the client both received from and sent to the same counterpart, in a risky community
    comm = c.feats.get("community")
    back = [aid for aid in {t.from_account_id for t in c.inc} if aid in {t.to_account_id for t in c.out}]
    risky_back = [aid for aid in back if c.senders.get(aid) and (c.senders[aid].features or {}).get("community") == comm
                  and c.senders[aid].risk_score >= 40]
    if len(risky_back) >= 2:
        refs = [t.id for t in c.out if t.to_account_id in risky_back][:6]
        return (22, f"Круговые переводы внутри группы: деньги ходят туда-обратно с {len(risky_back)} счетами",
                f"Топ ішіндегі айналма аударымдар: ақша {len(risky_back)} шотпен әрі-бері жүреді", refs)
    return None


def generic_purposes(c: MTCtx):
    """Many unrelated senders who all write the same template purpose («возврат долга», «за услуги») or send the
    same amount: people who really know the owner word it differently and send different sums."""
    strangers = [t for t in c.inc if (c.acc.id, t.from_account_id) not in c.pairs
                 and c.senders.get(t.from_account_id) and c.senders[t.from_account_id].kind == "person"]
    n = len({t.from_account_id for t in strangers})
    if n < 5:
        return None
    purposes = [((t.context or {}).get("purpose") or "").strip().lower() for t in strangers]
    filled = [p for p in purposes if p]
    if len(filled) >= 5:
        top = max(set(filled), key=filled.count)
        if filled.count(top) >= 0.8 * len(filled):
            return (14, f"Типовое назначение «{top}» от {n} не связанных с владельцем отправителей",
                    f"Иесімен байланысы жоқ {n} жіберушіден бірдей «{top}» мақсаты", c.ids(strangers))
    amounts = [round(t.amount, -3) for t in strangers]
    if amounts and len(set(amounts)) <= max(2, len(amounts) // 3):
        return (10, f"Много разных отправителей с одинаковыми суммами и без связи с владельцем ({n})",
                f"Бір-біріне ұқсас сомалармен көп бейтаныс жіберуші ({n})", c.ids(strangers))
    return None


def organizer(c: MTCtx):
    # one-way inflows from drop accounts; money that goes back and forth with them is the `circular` pattern
    risky_senders = [t for t in c.inc if (c.senders.get(t.from_account_id) and c.senders[t.from_account_id].risk_score >= DROP_THRESHOLD
                                          and (c.acc.id, t.from_account_id) not in c.pairs)]
    pr = c.feats.get("pagerank_pct", 0) or 0
    if len({t.from_account_id for t in risky_senders}) >= 2 and pr >= 0.8:
        return (34, f"Признаки организатора: получает от {len({t.from_account_id for t in risky_senders})} дроп-счетов, высокая центральность в графе",
                f"Ұйымдастырушы белгілері: {len({t.from_account_id for t in risky_senders})} дроп-шоттан алады, графта орталық", c.ids(risky_senders))
    return None


SCENARIO_RULES = [classic_drop, fast_cashout, smurfing, turnover_vs_income, rented_card, senders_are_victims, linked_to_caught,
                  loan_then_forward, dormant_awakened, circular, generic_purposes, organizer]


# ---------- mitigating rules (legitimate cases) ------------------------------------------------------
def m_salary(c: MTCtx):
    sal = [t for t in c.inc if (c.senders.get(t.from_account_id) and c.senders[t.from_account_id].kind == "employer")]
    if len(sal) >= 2:
        kind = "пенсия" if c.income.get("pension") else "зарплата"
        return (18, f"Регулярный доход ({kind}) от организации — {len(sal)} поступлений",
                f"Ұйымнан тұрақты табыс ({kind}) — {len(sal)} түсім", c.ids(sal))
    return None


def m_business(c: MTCtx):
    biz = [t for t in c.inc if (c.senders.get(t.from_account_id) and c.senders[t.from_account_id].kind == "merchant")]
    if len(biz) >= 3:
        return (14, f"Похоже на ИП/самозанятого: регулярные поступления от эквайринга/клиентов ({len(biz)})",
                f"ЖК/өзін-өзі жұмыспен қамтыған сияқты: тұрақты түсімдер ({len(biz)})", c.ids(biz))
    return None


def _mutual_calm(c: MTCtx) -> list[Transfer]:
    """Incoming transfers from people the client also pays, leaving out counterparties the graph already scores
    as risky: money going back and forth inside a drop group is not «family»."""
    return [t for t in c.inc if (c.acc.id, t.from_account_id) in c.pairs
            and c.senders.get(t.from_account_id) and c.senders[t.from_account_id].risk_score < 40]


def m_family(c: MTCtx):
    mutual = _mutual_calm(c)
    if len(mutual) >= 2:
        return (10, f"Взаимные переводы со знакомыми людьми ({len({t.from_account_id for t in mutual})}) — похоже на семью/друзей",
                f"Таныс адамдармен өзара аударымдар ({len({t.from_account_id for t in mutual})})", c.ids(mutual))
    return None


def m_fundraiser(c: MTCtx):
    fl = c.acc.flags or {}
    small_in = [t for t in c.inc if t.amount <= 20_000]
    out_merch = [t for t in c.out if c.recipients.get(t.to_account_id) and c.recipients[t.to_account_id].kind == "merchant"]
    if fl.get("decoy") or (len(small_in) >= 4 and out_merch and len(c.out) <= 3):
        return (16, "Похоже на сбор средств (на лечение/подарок): много мелких поступлений и выплата организации",
                "Қаражат жинауға ұқсайды (емдеуге/сыйлыққа): көп ұсақ түсім және ұйымға төлем", c.ids(small_in))
    return None


def m_marketplace(c: MTCtx):
    biz_in = [t for t in c.inc if (c.senders.get(t.from_account_id) and c.senders[t.from_account_id].kind == "merchant")]
    purchases = [t for t in c.out if c.recipients.get(t.to_account_id) and c.recipients[t.to_account_id].kind == "merchant"]
    if biz_in and purchases and not (c.acc.flags or {}).get("gt_drop"):
        return (10, "Похоже на продавца на маркетплейсе: поступления от площадки и обычные покупки",
                "Маркетплейс сатушысына ұқсайды: алаңнан түсімдер және әдеттегі сатып алулар", c.ids(biz_in))
    return None


def m_debt(c: MTCtx):
    mutual = _mutual_calm(c)
    if len(mutual) == 1 and c.distinct_senders <= 2:
        return (8, "Единичный встречный перевод — похоже на возврат долга", "Жеке қарсы аударым — қарызды қайтаруға ұқсайды", [mutual[0].id])
    return None


MITIGATION_RULES = [m_salary, m_business, m_family, m_fundraiser, m_marketplace, m_debt]


def assess(db: Session, client: Client) -> dict:
    from app.dna import profile as dna_profile

    acc = db.query(Account).filter_by(client_id=client.id).first()
    if not acc:
        return _empty()
    inc = db.query(Transfer).filter(Transfer.to_account_id == acc.id, Transfer.status == "completed").all()
    out = db.query(Transfer).filter(Transfer.from_account_id == acc.id, Transfer.status == "completed").all()
    senders = {t.from_account_id: db.get(Account, t.from_account_id) for t in inc}
    recipients = {t.to_account_id: db.get(Account, t.to_account_id) for t in out}
    loans = db.query(Loan).filter(Loan.client_id == client.id, Loan.status == "approved").all()

    c = MTCtx(db=db, client=client, acc=acc, inc=inc, out=out, senders=senders, recipients=recipients, loans=loans)
    # reciprocal pairs and graph helpers
    c.pairs = {(t.from_account_id, t.to_account_id) for t in out}  # (acc, sender) present ⇒ acc has sent to sender
    c.hw_profile = dna_profile.as_dict(db, dna_profile.get(db, client.id))

    income: dict[str, float] = {}
    for t in inc:
        s = senders.get(t.from_account_id)
        if s:
            income[_income_source(s, t)] = income.get(_income_source(s, t), 0) + t.amount
    for loan in loans:
        income["loans"] = income.get("loans", 0) + loan.amount
    c.income = income
    flows: dict[str, float] = {}
    for t in out:
        d = recipients.get(t.to_account_id)
        if d:
            flows[_flow_category(d)] = flows.get(_flow_category(d), 0) + t.amount
    c.flows = flows

    fired, role_hint = [], None
    for rule in SCENARIO_RULES:
        res = rule(c)
        if res:
            pts, ru, kk, refs = res
            fired.append({"code": rule.__name__, "points": pts, "ru": ru, "kk": kk, "refs": refs or []})
            if rule.__name__ == "organizer":
                role_hint = "organizer"
    mitig = []
    for rule in MITIGATION_RULES:
        res = rule(c)
        if res:
            pts, ru, kk, refs = res
            mitig.append({"code": rule.__name__, "points": pts, "ru": ru, "kk": kk, "refs": refs or []})

    raw = sum(r["points"] for r in fired)
    cut = sum(m["points"] for m in mitig)
    index = max(0, min(100, round(raw - cut)))
    fired.sort(key=lambda r: -r["points"])
    return {
        "index": index, "level": level_of(index), "role_hint": role_hint,
        "reasons": fired, "mitigations": mitig,
        "income": {"by_source": {k: round(v) for k, v in income.items()}, "monthly": round(c.declared_month),
                   "labels": INCOME_RU},
        "flows": {"by_category": {k: round(v) for k, v in flows.items()}, "labels": FLOW_RU},
        "turnover": round(c.turnover), "in_sum": round(c.in_sum),
        "transit_ratio": c.feats.get("transit_ratio"), "median_dwell_min": c.feats.get("median_dwell_min"),
        "graph": {"risk_score": acc.risk_score, "pagerank_pct": c.feats.get("pagerank_pct"),
                  "community": c.feats.get("community"), "confirmed": bool(c.feats.get("confirmed")),
                  "from_risky_share": c.feats.get("from_risky_share"), "reasons": c.feats.get("reasons", [])},
        "counts": {"in": len(inc), "out": len(out), "senders": c.distinct_senders},
    }


def _empty() -> dict:
    return {"index": 0, "level": "low", "role_hint": None, "reasons": [], "mitigations": [],
            "income": {"by_source": {}, "monthly": 0, "labels": INCOME_RU},
            "flows": {"by_category": {}, "labels": FLOW_RU}, "turnover": 0, "in_sum": 0,
            "transit_ratio": None, "median_dwell_min": None,
            "graph": {"risk_score": 0, "pagerank_pct": None, "community": None, "confirmed": False,
                      "from_risky_share": None, "reasons": []}, "counts": {"in": 0, "out": 0, "senders": 0}}
