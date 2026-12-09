"""Deterministic synthetic bank: normal clients, merchants, salaries and 3 embedded drop networks."""
import random
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models import Account, Client, TrustedContact, Transfer
from app.security import new_link_code

FIRST = ["Арман", "Ерлан", "Дамир", "Санжар", "Нурсултан", "Асхат", "Олжас", "Жандос", "Руслан", "Ильяс",
         "Айгерим", "Динара", "Жанна", "Асель", "Мадина", "Камила", "Алия", "Гульмира", "Сабина", "Томирис",
         "Максим", "Андрей", "Ольга", "Елена", "Сергей", "Наталья", "Тимур", "Азамат", "Бекзат", "Аружан"]
LAST = ["Абенов", "Бекова", "Сериков", "Жумабаева", "Касымов", "Нурланова", "Ospanов", "Сагинтаев", "Ким",
        "Иванов", "Петрова", "Тулегенов", "Ахметжанова", "Есенов", "Байжанова", "Муканов", "Смагулова",
        "Утепов", "Кенжебаева", "Рахимов"]
LAST = [n.replace("Ospanов", "Оспанов") for n in LAST]
MERCHANTS = ["ТОО «Magnum Cash&Carry»", "ИП «Аптека Здоровье»", "АО «Алматы Су»", "ТОО «АлматыЭнергоСбыт»",
             "ИП «Кофейня Daily»", "ТОО «Small»", "ИП «Ремонт обуви»", "ТОО «Технодом»", "АО «Казахтелеком»",
             "ТОО «Sulpak»", "ИП «Фрукты-овощи»", "ТОО «Galmart»", "ТОО «Арбуз»", "ИП «Стоматология Smile»",
             "ТОО «Chocofood»", "ИП «Цветы»", "ТОО «Meloman»", "АО «Air Astana»", "ТОО «Kinopark»", "ИП «Такси Алем»"]
EMPLOYERS = ["АО «КазМунайГаз»", "ТОО «Kolesa Group»", "КГУ «Школа-гимназия №25»", "ТОО «Glovo KZ»",
             "АО «Казпочта»", "ГКП «Городская поликлиника №5»"]
EXT_BANKS = ["Kaspi", "Halyk", "Freedom", "Jusan", "Forte"]

DEMO_CLIENTS = [
    # name, age, phone, balance, card last4
    ("Сауле Ахметова", 67, "+77015551201", 2_300_000, "3381"),
    ("Айдар Ахметов", 38, "+77015551202", 640_000, "7720"),
    ("Ерлан Нурланов", 45, "+77015551203", 910_000, "1044"),
    ("Динара Касымова", 33, "+77015551204", 420_000, "5530"),
    ("Нурлан Сейткали", 52, "+77015551205", 1_250_000, "6612"),
    ("Асель Жумабаева", 29, "+77015551206", 180_000, "2207"),
    ("Бауыржан Оспанов", 61, "+77015551207", 760_000, "9145"),
    ("Гульнара Ибраева", 70, "+77015551208", 530_000, "4058"),
    ("Тимур Ким", 41, "+77015551209", 1_040_000, "8836"),
]

# Cards the demo scenario relies on (external, part of drop networks)
SCAM_CARD = ("Kaspi", "4417")        # main scenario recipient
SIGNAL_CARD = ("Freedom", "5512")    # "incoming Antifraud-centre signal" target


def mask(last4: str) -> str:
    return f"•• {last4}"


class _Gen:
    def __init__(self, db: Session, seed: int, now: datetime):
        self.db, self.rng, self.now = db, random.Random(seed), now
        self.start = now - timedelta(days=30)
        self.used_last4: set[str] = set()
        self.transfers: list[Transfer] = []

    def last4(self) -> str:
        while True:
            x = f"{self.rng.randint(1000, 9999)}"
            if x not in self.used_last4:
                self.used_last4.add(x)
                return x

    def account(self, owner, bank="BCC", kind="person", external=False, last4=None, age_days=None,
                client_id=None, flags=None) -> Account:
        last4 = last4 or self.last4()
        self.used_last4.add(last4)
        age_days = age_days if age_days is not None else self.rng.randint(300, 3600)
        a = Account(client_id=client_id, owner_name=owner, bank=bank, card_mask=mask(last4),
                    card_key=f"{bank.lower()}:{last4}", kind=kind, is_external=external,
                    opened_at=self.now - timedelta(days=age_days), flags=flags or {})
        self.db.add(a)
        return a

    def person_name(self) -> str:
        first, last = self.rng.choice(FIRST), self.rng.choice(LAST)
        female = first in FIRST[10:20] or first in ("Ольга", "Елена", "Наталья", "Аружан")
        if female and not last.endswith("а"):
            last += "а"
        if not female and last.endswith("ва"):
            last = last[:-1]
        return f"{first} {last}"

    def t(self, a: Account, b: Account, amount: float, when: datetime, **ctx):
        self.transfers.append(Transfer(from_account_id=a.id, to_account_id=b.id, amount=round(amount, -2),
                                       created_at=when, status="completed", synthetic=True, context=ctx))

    def rand_time(self, days_from=0.0, days_to=30.0) -> datetime:
        return self.start + timedelta(seconds=self.rng.uniform(days_from * 86400, days_to * 86400))


def generate(db: Session, seed: int = 42, now: datetime | None = None) -> dict:
    g = _Gen(db, seed, now or datetime.now())
    rng = g.rng

    clients, client_acc = [], []
    for name, age, phone, balance, l4 in DEMO_CLIENTS:
        c = Client(name=name, age=age, phone=phone, balance=balance, language="ru")
        db.add(c)
        db.flush()
        clients.append(c)
        client_acc.append(g.account(name, last4=l4, client_id=c.id))
    saule, aidar = clients[0], clients[1]
    saule.deposit = 4_500_000  # savings: the "close the deposit and hand cash to a courier" scheme targets exactly this
    # The demo's trusted contact is already active (accepted earlier); Telegram is linked with /start CODE and no
    # phone check, since the presenter's real number differs from the demo one. Loans stay instant for the main
    # scenario ("take a loan, then transfer"); contacts added in the app confirm loans by default.
    db.add(TrustedContact(client_id=saule.id, name="Айдар", relation="сын", phone=aidar.phone, status="active",
                          link_code=new_link_code("SAULE"), amount_threshold=100_000, confirm_new=True,
                          confirm_loans=False, notify_all=True, verify_phone=False))

    persons = [g.account(g.person_name()) for _ in range(300)]
    externals = [g.account(g.person_name(), bank=rng.choice(EXT_BANKS), external=True) for _ in range(60)]
    merchants = [g.account(m, kind="merchant", age_days=rng.randint(700, 4000)) for m in MERCHANTS]
    suppliers = [g.account(f"Поставщик {i + 1}", bank=rng.choice(EXT_BANKS), kind="merchant", external=True)
                 for i in range(5)]
    employers = [g.account(e, kind="employer", age_days=rng.randint(2000, 5000)) for e in EMPLOYERS]
    pension = g.account("НАО «Правительство для граждан» (пенсия)", kind="employer", age_days=5000)
    db.flush()

    # --- normal life -------------------------------------------------------------------------------
    everyone = persons + client_acc[2:]
    for p in everyone:
        if rng.random() < 0.7:
            g.t(rng.choice(employers), p, rng.uniform(250_000, 700_000), g.rand_time(1, 28), kind="salary")
        friends = rng.sample(persons + client_acc[2:], rng.randint(2, 4))
        friends += rng.sample(externals, 1) if rng.random() < 0.4 else []
        for f in friends:
            if f is p:
                continue
            for _ in range(rng.randint(1, 3)):
                g.t(p, f, rng.uniform(3_000, 60_000), g.rand_time(), kind="p2p")
            if rng.random() < 0.55:
                for _ in range(rng.randint(1, 2)):
                    g.t(f, p, rng.uniform(3_000, 50_000), g.rand_time(), kind="p2p")
        for _ in range(rng.randint(3, 9)):
            g.t(p, rng.choice(merchants), rng.uniform(2_000, 40_000), g.rand_time(), kind="payment")
    for m in merchants:  # weekly payout to supplier
        for week in range(4):
            g.t(m, rng.choice(suppliers), rng.uniform(200_000, 900_000), g.rand_time(week * 7 + 5, week * 7 + 7),
                kind="payout")

    # legit "fast transit" look-alikes: group collections forwarded to a shop (realistic false positives)
    decoys = [g.account(g.person_name(), age_days=rng.randint(5, 40), flags={"decoy": "сбор денег на подарок"})
              for _ in range(4)]
    db.flush()
    for org in decoys:
        day = rng.uniform(3, 26)
        last = g.start
        for f in rng.sample(persons, rng.randint(4, 6)):
            last = max(last, g.rand_time(day, day + 0.5))
            g.t(f, org, rng.uniform(5_000, 20_000), last, kind="p2p")
        g.t(org, rng.choice(merchants), 70_000, last + timedelta(minutes=rng.uniform(15, 60)), kind="payment")

    # Saule & Aidar: a calm, repetitive history (so "transfer to son" stays low risk). Anchored to midnight so the
    # hour-of-day is a stable daily rhythm (BCC Fraud DNA learns it); the rest of the bank keeps wall-clock times.
    day0 = g.start.replace(hour=0, minute=0, second=0, microsecond=0)
    s_acc, a_acc = client_acc[0], client_acc[1]
    g.t(pension, s_acc, 148_000, day0 + timedelta(days=5, hours=10), kind="pension")
    g.t(pension, s_acc, 148_000, day0 + timedelta(days=28, hours=10), kind="pension")
    for d, amt in ((3, 30_000), (9, 50_000), (16, 25_000), (22, 60_000), (27, 40_000)):
        g.t(s_acc, a_acc, amt, day0 + timedelta(days=d, hours=13), kind="p2p")
    g.t(a_acc, s_acc, 20_000, day0 + timedelta(days=12, hours=19), kind="p2p")
    for d in (2, 6, 11, 15, 19, 24, 29):
        g.t(s_acc, rng.choice(merchants[:5]), rng.uniform(4_000, 18_000), day0 + timedelta(days=d, hours=11),
            kind="payment")
    g.t(rng.choice(employers), a_acc, 520_000, day0 + timedelta(days=10, hours=9), kind="salary")
    for d in (4, 14, 25):
        g.t(a_acc, rng.choice(merchants), rng.uniform(5_000, 30_000), day0 + timedelta(days=d, hours=18),
            kind="payment")

    # --- drop networks -----------------------------------------------------------------------------
    cash = g.account("Наличные (банкоматы)", bank="ATM", kind="cash", external=True, last4="0000", age_days=5000)
    victim_pool = [p for p in persons]
    rng.shuffle(victim_pool)
    networks = [
        {"name": "Сеть A «безопасный счёт»", "victims": 12, "l1": 3, "l2": 1,
         "ext_l1": SCAM_CARD, "ext_direct": 4, "cashout": [("Halyk", None)], "complaint": True},
        {"name": "Сеть B «встречный кредит»", "victims": 12, "l1": 4, "l2": 2,
         "ext_l1": SIGNAL_CARD, "ext_direct": 3, "cashout": [("Kaspi", None), ("Jusan", None)], "complaint": True,
         "extra_victims": [client_acc[7]]},
        {"name": "Сеть C «инвестиции» (без жалоб)", "victims": 10, "l1": 3, "l2": 1,
         "ext_l1": None, "ext_direct": 0, "cashout": [("Kaspi", None), ("Forte", None)], "complaint": False},
    ]
    summary = []
    for ni, net in enumerate(networks):
        tag = {"network": ni + 1}
        gt = {"gt_drop": True, **tag}
        l1 = [g.account(g.person_name(), age_days=rng.randint(4, 20), flags=dict(gt)) for _ in range(net["l1"])]
        l2 = [g.account(g.person_name(), age_days=rng.randint(4, 25), flags=dict(gt)) for _ in range(net["l2"])]
        outs = [g.account(g.person_name(), bank=b, external=True, last4=l4, age_days=rng.randint(10, 60),
                          flags=dict(gt)) for b, l4 in net["cashout"]]
        ext_l1 = None
        if net["ext_l1"]:
            b, l4 = net["ext_l1"]
            ext_l1 = g.account(g.person_name(), bank=b, external=True, last4=l4, age_days=30, flags=dict(gt))
            outs.append(ext_l1)
        if net["complaint"]:
            l1[0].flags = {**l1[0].flags, "complaints": 1}
        db.flush()

        victims = [victim_pool.pop() for _ in range(net["victims"])] + net.get("extra_victims", [])
        for v in victims:
            v.flags = {**(v.flags or {}), "gt_victim": True, **tag}
        for vi, v in enumerate(victims):
            when = g.rand_time(3, 29)
            amount = rng.uniform(300_000, 2_500_000)
            call = rng.random() < 0.65
            direct = ext_l1 is not None and (vi < net["ext_direct"] or v in net.get("extra_victims", []))
            if direct:
                g.t(v, ext_l1, amount, when, kind="victim", call_active=call)
                continue
            d1 = l1[(vi - (net["ext_direct"] if ext_l1 else 0)) % len(l1)]
            g.t(v, d1, amount, when, kind="victim", call_active=call)
            t1 = when + timedelta(minutes=rng.uniform(1, 10))
            d2 = rng.choice(l2)
            g.t(d1, d2, amount * rng.uniform(0.95, 0.98), t1, kind="drop")
            t2 = t1 + timedelta(minutes=rng.uniform(2, 12))
            rest = amount * 0.93
            targets = rng.sample(outs + [cash], 2)
            share = rng.uniform(0.4, 0.7)
            g.t(d2, targets[0], rest * share, t2, kind="cashout")
            g.t(d2, targets[1], rest * (1 - share), t2 + timedelta(minutes=rng.uniform(1, 6)), kind="cashout")
        summary.append({"name": net["name"], "victims": len(victims), "droppers": len(l1) + len(l2) + len(outs)})

    db.flush()
    mt = add_money_trail_clients(g, db, rng, persons, merchants, employers, pension, cash, client_acc)

    db.add_all(g.transfers)
    db.commit()
    return {"accounts": db.query(Account).count(), "transfers": len(g.transfers), "networks": summary,
            "money_trail_clients": mt}


# BCC Fraud DNA — «Денежный след»: deterministic clients, one per scenario, plus legitimate controls that must stay
# low. Names are only labels; sex / nationality / region never enter the score. The drops are flagged gt_drop so the
# drop-graph metrics stay honest; the legitimate clients are not. Returned for the README / demo table.
MONEY_TRAIL_DEMO: list[dict] = []


def add_money_trail_clients(g, db, rng, persons, merchants, employers, pension, cash, client_acc) -> list[dict]:
    from app.models import Loan

    now = g.now
    phone = [77025550000]
    out: list[dict] = []

    def mk(name, age, balance, flags=None, age_days=None):
        phone[0] += 1
        c = Client(name=name, age=age, phone=f"+{phone[0]}", balance=round(balance, -2), language="ru")
        db.add(c)
        db.flush()
        acc = g.account(name, client_id=c.id, flags=flags or {},
                        age_days=age_days if age_days is not None else rng.randint(600, 2500))
        db.flush()
        return c, acc

    def stranger(age_days=None, flags=None):
        a = g.account(g.person_name(), age_days=age_days if age_days is not None else rng.randint(300, 2500), flags=flags)
        db.flush()
        return a

    def extcard(bank=None):  # an external card money is split onto (scored by the graph on its own merits)
        a = g.account(g.person_name(), bank=bank or rng.choice(EXT_BANKS), external=True, age_days=rng.randint(10, 80))
        db.flush()
        return a

    def recent(days_ago, hour=14):
        return (now - timedelta(days=days_ago)).replace(hour=hour, minute=rng.randint(0, 59))

    scam_acc = db.query(Account).filter_by(card_key=f"kaspi:{SCAM_CARD[1]}").first()
    signal_acc = db.query(Account).filter_by(card_key=f"freedom:{SIGNAL_CARD[1]}").first()
    GT = {"gt_drop": True}
    # cash-out points shared by the drops: the ATM (kind cash, excluded from graph metrics) and the existing
    # scheme cards already flagged gt_drop. Reusing them keeps the chain «Сауле → дроп → сеть» visible and avoids
    # scattering new external nodes that would skew precision/recall.
    cashout_targets = [a for a in (cash, scam_acc, signal_acc) if a]
    payout = lambda: rng.choice(cashout_targets)

    # 1 — classic drop: many strangers in, fast forward out (one cash-out to the main scam card ⇒ visible chain)
    c, acc = mk("Дамир Сапаров", 24, 30_000, flags=dict(GT), age_days=14)
    for i in range(8):
        s = stranger(age_days=rng.randint(300, 2000))
        amt = rng.uniform(150_000, 450_000)
        w = recent(rng.uniform(1, 3), hour=rng.randint(9, 22))
        g.t(s, acc, amt, w, kind="in")
        tgt = scam_acc if (i == 0 and scam_acc) else payout()
        g.t(acc, tgt, amt * 0.95, w + timedelta(minutes=rng.uniform(2, 20)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "classic_drop", "gt_drop": True})

    # 2 — smurfing: a few big inflows split into many small transfers to different cards (needs distinct cards)
    c, acc = mk("Жанна Кыдыр", 21, 40_000, flags=dict(GT), age_days=12)
    for _ in range(8):
        g.t(stranger(), acc, rng.uniform(140_000, 220_000), recent(rng.uniform(2, 4)), kind="in")
    for _ in range(8):
        g.t(acc, extcard(), rng.uniform(60_000, 140_000), recent(rng.uniform(1, 2), hour=rng.randint(0, 23)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "smurfing", "gt_drop": True})

    # 3 — turnover ≫ income: a young client with no salary, large pass-through
    c, acc = mk("Асхат Нуртаев", 19, 15_000, flags=dict(GT), age_days=10)
    for _ in range(5):
        amt = rng.uniform(250_000, 400_000)
        w = recent(rng.uniform(1, 5))
        g.t(stranger(), acc, amt, w, kind="in")
        g.t(acc, payout(), amt * 0.94, w + timedelta(minutes=rng.uniform(5, 40)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "turnover_vs_income", "gt_drop": True})

    # 4 — organiser: receives from several drop accounts and a few strangers, central node, cashes out
    org_sources = [db.query(Account).join(Client, Account.client_id == Client.id)
                   .filter(Client.name == nm).first() for nm in ("Дамир Сапаров", "Жанна Кыдыр", "Асхат Нуртаев")]
    c, acc = mk("Руслан Оразов", 35, 50_000, flags=dict(GT), age_days=18)
    for s in [s for s in org_sources if s] + [stranger() for _ in range(3)]:
        w = recent(rng.uniform(1, 2))
        g.t(s, acc, rng.uniform(300_000, 500_000), w, kind="in")
    for _ in range(3):
        g.t(acc, payout(), rng.uniform(350_000, 550_000), recent(rng.uniform(0.5, 1)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "organizer", "gt_drop": True})

    # 5 — dormant account suddenly active (opened years ago, no activity until the last days)
    c, acc = mk("Гульмира Серик", 57, 20_000, flags=dict(GT), age_days=1300)
    for _ in range(5):
        amt = rng.uniform(200_000, 400_000)
        w = recent(rng.uniform(0.5, 2.5))
        g.t(stranger(age_days=1300), acc, amt, w, kind="in")
        g.t(acc, payout(), amt * 0.95, w + timedelta(minutes=rng.uniform(5, 30)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "dormant_awakened", "gt_drop": True})

    # 6 — rented/sold card: normal small history, then recent large pass-through from a foreign device at night
    c, acc = mk("Ильяс Тулеу", 30, 120_000, flags=dict(GT), age_days=500)
    for d in (26, 20, 14, 9, 4):
        g.t(acc, rng.choice(merchants[:5]), rng.uniform(4_000, 15_000), (now - timedelta(days=d)).replace(hour=12), kind="payment")
    for _ in range(4):
        amt = rng.uniform(200_000, 350_000)
        w = recent(rng.uniform(0.5, 2), hour=rng.choice([2, 3, 4]))
        g.t(stranger(), acc, amt, w, kind="in", device_id="android-rent-55")
        g.t(acc, payout(), amt * 0.95, w + timedelta(minutes=rng.uniform(3, 20)), kind="cashout", device_id="android-rent-55")
    out.append({"client_id": c.id, "name": c.name, "scenario": "rented_card", "gt_drop": True})

    # 7 — senders are victims: inflows from people who were "under a call", then forwarded on
    c, acc = mk("Нуржан Болат", 42, 25_000, flags=dict(GT), age_days=16)
    for _ in range(3):
        v = stranger(flags={"gt_victim": True})
        amt = rng.uniform(300_000, 600_000)
        w = recent(rng.uniform(1, 3))
        g.t(v, acc, amt, w, kind="victim", call_active=True)
        g.t(acc, payout(), amt * 0.95, w + timedelta(minutes=rng.uniform(4, 25)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "senders_are_victims", "gt_drop": True})

    # 8 — loan then forward to third parties
    c, acc = mk("Берик Асан", 46, 60_000, age_days=1500)
    g.t(rng.choice(employers), acc, 480_000, now - timedelta(days=20, hours=-9), kind="salary")
    loan_amt = 2_000_000
    lw = recent(2, hour=15)
    db.add(Loan(client_id=c.id, amount=loan_amt, status="approved", created_at=lw))
    g.t(acc, extcard("Kaspi"), loan_amt * 0.95, lw + timedelta(hours=1), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "loan_then_forward", "gt_drop": False})

    # --- legitimate controls (must stay low; never flagged gt_drop) --------------------------------
    acq = g.account("ТОО «Kaspi Pay» (эквайринг)", kind="merchant", external=True, age_days=3000)
    platform = g.account("Upwork Escrow Inc.", bank="Freedom", kind="merchant", external=True, age_days=2500)
    shop = g.account("Kaspi Магазин (выплата продавцу)", kind="merchant", age_days=2500)
    clinic = rng.choice(merchants)
    db.flush()

    # A — sole trader (ИП, coffee shop): regular acquiring income, pays suppliers, keeps money
    c, acc = mk("Санжар Ибрай (ИП)", 36, 380_000)
    for d in range(2, 29, 3):
        g.t(acq, acc, rng.uniform(40_000, 120_000), (now - timedelta(days=d)).replace(hour=19), kind="acquiring")
    for d in (7, 14, 21, 28):
        g.t(acc, rng.choice(merchants), rng.uniform(60_000, 180_000), (now - timedelta(days=d)).replace(hour=11), kind="supplier")
    out.append({"client_id": c.id, "name": c.name, "scenario": "legit_sole_trader", "gt_drop": False})

    # B — freelancer with foreign clients: regular external platform payouts, spends on shops
    c, acc = mk("Алия Жакуп (фриланс)", 28, 540_000)
    for d in (25, 18, 11, 4):
        g.t(platform, acc, rng.uniform(250_000, 420_000), (now - timedelta(days=d)).replace(hour=20), kind="payout")
    for d in (23, 16, 9, 6, 2):
        g.t(acc, rng.choice(merchants), rng.uniform(20_000, 90_000), (now - timedelta(days=d)).replace(hour=rng.randint(10, 21)), kind="payment")
    out.append({"client_id": c.id, "name": c.name, "scenario": "legit_freelancer", "gt_drop": False})

    # C — family medical fundraiser: many small gifts in, one payout to a clinic
    c, acc = mk("Мадина Сайлау (сбор)", 33, 60_000, flags={"decoy": "сбор на лечение"}, age_days=200)
    last = now - timedelta(days=3)
    for _ in range(7):
        last = now - timedelta(days=rng.uniform(2.5, 3.5))
        g.t(stranger(), acc, rng.uniform(5_000, 20_000), last, kind="gift")
    g.t(acc, clinic, 110_000, last + timedelta(hours=rng.uniform(2, 8)), kind="payment")
    out.append({"client_id": c.id, "name": c.name, "scenario": "legit_fundraiser", "gt_drop": False})

    # D — marketplace seller: payouts from the marketplace, buys stock from shops
    c, acc = mk("Олжас Ким (маркетплейс)", 40, 300_000)
    for d in (24, 17, 10, 3):
        g.t(shop, acc, rng.uniform(120_000, 260_000), (now - timedelta(days=d)).replace(hour=18), kind="payout")
    for d in (22, 15, 8, 5):
        g.t(acc, rng.choice(merchants), rng.uniform(40_000, 120_000), (now - timedelta(days=d)).replace(hour=12), kind="supplier")
    out.append({"client_id": c.id, "name": c.name, "scenario": "legit_marketplace", "gt_drop": False})

    # --- three more drop scenarios. Added after the controls on purpose: the generator is seeded, so new random
    # draws placed earlier would silently reshuffle every client above. -----------------------------------------

    # 9 — linked to caught cards: second-line drop, receives from a card clients already complained about
    caught = next((a for a in db.query(Account).all() if (a.flags or {}).get("complaints")), None)
    c, acc = mk("Тимур Ахметов", 27, 20_000, flags=dict(GT), age_days=20)
    if caught:
        fed = sorted((t for t in g.transfers if t.to_account_id == caught.id), key=lambda t: t.created_at)[-3:]
        for src in fed:  # a slice of each victim sum is forwarded here minutes after it lands on the caught card
            amt = src.amount * rng.uniform(0.25, 0.35)
            w = src.created_at + timedelta(minutes=rng.uniform(3, 8))
            g.t(caught, acc, amt, w, kind="drop")
            g.t(acc, cash, amt * 0.95, w + timedelta(minutes=rng.uniform(4, 15)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "linked_to_caught", "gt_drop": True})

    # 10 — circular transfers: victim money is run back and forth inside a small group to blur the trail
    c, acc = mk("Ержан Касымов", 29, 35_000, flags=dict(GT), age_days=22)
    ring = [g.account(g.person_name(), age_days=rng.randint(6, 25), flags=dict(GT)) for _ in range(2)]
    db.flush()
    for i in range(3):
        w = recent(2 + i * 0.5, hour=11 + i)
        amt = rng.uniform(400_000, 600_000)
        g.t(stranger(), acc, amt, w, kind="in")
        a, b = ring if i % 2 == 0 else ring[::-1]
        step = lambda k: w + timedelta(minutes=5 * k + rng.uniform(1, 3))
        g.t(acc, a, amt * 0.98, step(1), kind="layering")
        g.t(a, b, amt * 0.97, step(2), kind="layering")
        g.t(b, acc, amt * 0.96, step(3), kind="layering")
        g.t(acc, b, amt * 0.95, step(4), kind="layering")
        g.t(b, a, amt * 0.94, step(5), kind="layering")
        g.t(a, acc, amt * 0.93, step(6), kind="layering")
        g.t(acc, cash, amt * 0.92, step(7), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "circular", "gt_drop": True})

    # 11 — template purposes: seven unrelated people each send the same sum with the same «возврат долга»;
    # the money sits for hours (not a fast transit), so the purpose pattern is what gives the account away
    c, acc = mk("Айдос Жумабек", 23, 25_000, flags=dict(GT), age_days=25)
    for i in range(7):
        w = recent(1 + i * 0.3, hour=10 + i)
        g.t(stranger(), acc, 200_000, w, kind="in", purpose="возврат долга")
        g.t(acc, cash, 190_000, w + timedelta(hours=rng.uniform(5, 9)), kind="cashout")
    out.append({"client_id": c.id, "name": c.name, "scenario": "generic_purposes", "gt_drop": True})

    MONEY_TRAIL_DEMO.clear()
    MONEY_TRAIL_DEMO.extend(out)
    return out
