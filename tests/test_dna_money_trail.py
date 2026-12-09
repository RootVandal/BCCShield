"""BCC Fraud DNA — «Денежный след»: a test per scenario and per legitimate case, role combinations,
determinism, no-OpenAI operation, and that protected attributes never move the score."""
import asyncio

import pytest

from app.db import SessionLocal
from app.dna import llm, money_trail, scoring
from app.models import Client
from app.seed import seed

MEDIUM = money_trail.MEDIUM


@pytest.fixture(scope="module")
def world():
    info = seed()
    by_scenario = {d["scenario"]: d["client_id"] for d in info["money_trail_clients"]}
    with SessionLocal() as db:
        yield db, by_scenario


def _mt(db, cid):
    return money_trail.assess(db, db.get(Client, cid))


# ---- one test per drop scenario: the signature rule fires -------------------------------------------
@pytest.mark.parametrize("scenario,min_index", [
    ("classic_drop", 75), ("smurfing", MEDIUM), ("turnover_vs_income", MEDIUM), ("organizer", 70),
    ("dormant_awakened", MEDIUM), ("rented_card", MEDIUM), ("senders_are_victims", MEDIUM),
    ("loan_then_forward", MEDIUM), ("linked_to_caught", MEDIUM), ("circular", MEDIUM), ("generic_purposes", MEDIUM),
])
def test_drop_scenario_fires_its_rule(world, scenario, min_index):
    db, by = world
    mt = _mt(db, by[scenario])
    codes = {r["code"] for r in mt["reasons"]}
    assert scenario in codes, (scenario, codes)
    assert mt["index"] >= min_index, mt["index"]


# ---- legitimate clients: never «high», a mitigation fires -------------------------------------------
@pytest.mark.parametrize("scenario,mitigation", [
    ("legit_sole_trader", "m_business"), ("legit_freelancer", "m_business"),
    ("legit_fundraiser", "m_fundraiser"), ("legit_marketplace", "m_marketplace"),
])
def test_legit_client_low_with_mitigation(world, scenario, mitigation):
    db, by = world
    mt = _mt(db, by[scenario])
    assert mt["level"] != "high", (scenario, mt["index"])
    assert mitigation in {m["code"] for m in mt["mitigations"]}, (scenario, mt["mitigations"])


def test_no_legit_client_is_above_low(world):
    db, by = world
    for scenario, cid in by.items():
        if scenario.startswith("legit"):
            assert _mt(db, cid)["level"] == "low", scenario


def test_ordinary_demo_clients_stay_low(world):
    """Saule, Aidar and the other everyday clients (no gt_drop flag) must not be pushed up by the drop rules."""
    db, by = world
    from app.models import Account
    scenario_ids = set(by.values())
    for c in db.query(Client).all():
        acc = db.query(Account).filter_by(client_id=c.id).first()
        if c.id in scenario_ids or (acc.flags or {}).get("gt_drop"):
            continue
        assert _mt(db, c.id)["level"] == "low", (c.name, _mt(db, c.id)["index"])


def test_classic_drop_explains_speed_and_senders(world):
    db, by = world
    mt = _mt(db, by["classic_drop"])
    codes = {r["code"] for r in mt["reasons"]}
    assert {"classic_drop", "fast_cashout"} <= codes
    assert mt["level"] == "high"


def test_circular_is_not_mistaken_for_family_or_organizer(world):
    db, by = world
    mt = _mt(db, by["circular"])
    assert "m_family" not in {m["code"] for m in mt["mitigations"]}
    assert "organizer" not in {r["code"] for r in mt["reasons"]}


def test_family_transfers_are_recognised(world):
    """Aidar and Saule send money to each other: that is a mitigation, not a list of strangers."""
    db, by = world
    aidar = db.query(Client).filter_by(name="Айдар Ахметов").first()
    assert "m_family" in {m["code"] for m in _mt(db, aidar.id)["mitigations"]}


# ---- role combinations (pure function) --------------------------------------------------------------
def test_role_combinations():
    assert scoring.role(80, 10)["code"] == "victim"      # acting unlike self, flow normal
    assert scoring.role(10, 80)["code"] == "drop"         # normal handwriting, flow like a drop
    assert scoring.role(80, 80)["code"] == "rented_card"  # both high
    assert scoring.role(10, 80, "organizer")["code"] == "organizer"
    assert scoring.role(10, 10)["code"] == "normal"


def test_organizer_client_gets_organizer_role(world):
    db, by = world
    c = db.get(Client, by["organizer"])
    fd = scoring.fraud_dna(db, c)
    assert fd["role"]["code"] == "organizer"


# ---- determinism ------------------------------------------------------------------------------------
def test_money_trail_is_deterministic(world):
    db, by = world
    cid = by["classic_drop"]
    assert _mt(db, cid)["index"] == _mt(db, cid)["index"]


# ---- works without OpenAI ---------------------------------------------------------------------------
def test_ai_is_optional_without_key(world):
    db, by = world
    card = scoring.fraud_dna(db, db.get(Client, by["classic_drop"]))
    assert asyncio.run(llm.analyze(card)) is None  # conftest clears OPENAI_API_KEY


# ---- recipient rating shown to the sender -----------------------------------------------------------
def test_recipient_rating_levels():
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as c:
        c.post("/api/demo/reset", headers={"X-Admin-Key": "test-admin-key"})
        scam = c.get("/api/recipient-dna", params={"bank": "Kaspi", "card": "4400430122334417"}).json()
        assert scam["level"] == "danger" and scam["score"] >= 70
        # digital profile of the recipient: the signs behind a bad rating, without «(+N)» tails
        assert scam["signs"] and all("(+" not in s["ru"] for s in scam["signs"]) and scam["known_days"] is not None
        son = c.get("/api/recipient-dna", params={"bank": "BCC", "phone": "+77015551202"}).json()
        assert son["level"] == "safe"
        assert son["signs"] == []          # an ordinary recipient's profile reveals nothing about their money
        unknown = c.get("/api/recipient-dna", params={"bank": "Halyk", "card": "4405620099990123"}).json()
        assert unknown["known"] is False and unknown["level"] == "unknown"


# ---- protected attributes do not change the score ---------------------------------------------------
def test_protected_attributes_do_not_affect_score(world):
    db, by = world
    c = db.get(Client, by["classic_drop"])
    before = _mt(db, c.id)["index"]
    c.name, c.language = "Чжан Вэй", "kk"   # different sex / nationality / language
    db.commit()
    assert _mt(db, c.id)["index"] == before
    db.rollback()
