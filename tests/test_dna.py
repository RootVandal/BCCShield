"""BCC Fraud DNA — the client's financial handwriting: profile from history, per-operation scoring, account takeover."""
from fastapi.testclient import TestClient

from app.db import SessionLocal
from app.dna import profile as dna_profile
from app.dna import scoring as dna_scoring
from app.main import app
from app.models import Account, Client
from app.risk import engine
from app.security import relative_key
from app.seed import seed

ADMIN = {"X-Admin-Key": "test-admin-key"}
RELATIVE = {"X-Relative-Key": relative_key(1)}  # Aidar, Saule's trusted contact

# a known device at a usual daytime hour — the client acting normally
OWN = {"device_id": "iphone-saule", "hour": 13}
# a new device in the middle of the night — someone else logged in
TAKEOVER = {"device_id": "win-chrome-9f", "device_name": "Windows ПК", "hour": 3, "pasted": True,
            "fill_seconds": 2, "screens": ["home", "transfer"]}


def _dna(resp: dict) -> dict:
    return resp["assessment"]["context"]["dna"]


def _row(dna: dict, param: str) -> dict:
    return next(r for r in dna["rows"] if r["param"] == param)


def test_profile_is_built_from_seed_and_has_the_usual_range():
    seed()
    with SessionLocal() as db:
        prof = dna_profile.as_dict(db, dna_profile.get(db, 1))
        assert prof["ops_count"] >= 3 and prof["enough_history"]
        # Saule's own daytime transfers (5–60k), never the pension (that is incoming)
        assert 4_000 <= prof["amount"]["min"] <= 10_000
        assert prof["amount"]["max"] <= 70_000
        assert sum(prof["hours"]) == prof["ops_count"]
        assert any(d["device_id"] == "iphone-saule" for d in prof["devices"])
        assert prof["recipients"], "the son is a frequent recipient"


def test_transfer_to_son_from_own_device_is_low():
    with TestClient(app) as c:
        c.post("/api/demo/reset", headers=ADMIN)
        r = c.post("/api/clients/1/transfers", json={"bank": "BCC", "phone": "+7 701 555 12 02", "amount": 40_000,
                                                     "behavior": {**OWN, "fill_seconds": 20}}).json()
        assert r["action"] == "completed", r
        dna = _dna(r)
        assert dna["index"] is not None and dna["index"] < 40, dna
        assert _row(dna, "device")["anomaly"] is False
        assert _row(dna, "time")["anomaly"] is False


def test_account_takeover_new_device_night_large_new_recipient():
    with TestClient(app) as c:
        c.post("/api/demo/reset", headers=ADMIN)
        # the presenter stages a login from a new device at 03:00 (no phone call)
        s = c.post("/api/clients/1/session", json={"device": "win-chrome-9f", "name": "Windows ПК", "hour": 3},
                   headers=ADMIN).json()
        assert s["new_device"] is True
        r = c.post("/api/clients/1/transfers", json={"bank": "Kaspi", "card": "5500 1234 9999 0001",
                                                     "amount": 850_000, "behavior": TAKEOVER}).json()
        assert r["action"] == "pending_relative", r
        dna = _dna(r)
        assert dna["index"] >= 80, dna
        assert _row(dna, "device")["anomaly"] and _row(dna, "time")["anomaly"]
        assert _row(dna, "amount")["anomaly"] and _row(dna, "recipient")["anomaly"]
        # the family sees a plain-language headline, not a bare number
        assert any(x["code"] == "dna" for x in r["assessment"]["reasons"])
        tid = r["transfer"]["id"]
        report = c.get(f"/api/transfers/{tid}/dna").json()
        assert report["index"] == dna["index"]
        # the analyst's «Остановлено Fraud DNA» tile counts it
        assert c.get("/api/metrics").json()["dna_paused"] == 1


def test_dictation_scenario_amount_and_recipient_anomalous_device_and_time_normal():
    """Scenario 1: Saule, on her own phone in daytime, is talked into a big transfer to a stranger's card.
    DNA must be honest — device and time are normal, amount, recipient and navigation are not."""
    with TestClient(app) as c:
        c.post("/api/demo/reset", headers=ADMIN)
        r = c.post("/api/clients/1/transfers", json={"bank": "Kaspi", "card": "4400 4301 2233 4417",
                                                     "amount": 900_000,
                                                     "behavior": {**OWN, "pasted": True, "fill_seconds": 3}}).json()
        dna = _dna(r)
        assert _row(dna, "amount")["anomaly"] is True
        assert _row(dna, "recipient")["anomaly"] is True
        assert _row(dna, "device")["anomaly"] is False
        assert _row(dna, "time")["anomaly"] is False


def test_rejected_operations_do_not_enter_the_profile():
    with TestClient(app) as c:
        c.post("/api/demo/reset", headers=ADMIN)
        before = c.get("/api/clients/1/dna").json()["profile"]["ops_count"]
        r = c.post("/api/clients/1/transfers", json={"bank": "Kaspi", "card": "5500 1234 9999 0001",
                                                     "amount": 850_000, "behavior": TAKEOVER}).json()
        assert r["action"] == "pending_relative"
        tid = r["transfer"]["id"]
        c.post(f"/api/transfers/{tid}/decision", json={"decision": "reject"}, headers=RELATIVE)
        after = c.get("/api/clients/1/dna").json()["profile"]["ops_count"]
        assert after == before, "a family-rejected transfer must not be learnt"


def test_little_history_gives_no_index_and_does_not_crash():
    with TestClient(app) as c:
        c.post("/api/demo/reset", headers=ADMIN)
        cid = c.post("/api/clients", json={"name": "Гульнар Тестова", "age": 70}).json()["id"]
        prof = c.get(f"/api/clients/{cid}/dna").json()["profile"]
        assert prof["enough_history"] is False and prof["ops_count"] < 3
        r = c.post(f"/api/clients/{cid}/transfers", json={"bank": "BCC", "phone": "+7 701 555 12 02",
                                                          "amount": 20_000, "behavior": {}}).json()
        dna = _dna(r)
        assert dna["enough_history"] is False and dna["index"] is None
        assert dna["note"] and "истор" in dna["note"]["ru"].lower()


def test_index_is_deterministic():
    seed()
    with SessionLocal() as db:
        client = db.get(Client, 1)
        src = db.query(Account).filter_by(client_id=1).first()
        dst = engine.find_or_create_recipient(db, "Kaspi", "5500 1234 9999 0001", None)
        behavior = {"device_id": "win-chrome-9f", "hour": 3, "pasted": True, "fill_seconds": 2}
        a1 = engine.evaluate(engine.build_ctx(db, client, src, dst, 850_000, behavior))
        a2 = engine.evaluate(engine.build_ctx(db, client, src, dst, 850_000, behavior))
        assert a1["context"]["dna"]["index"] == a2["context"]["dna"]["index"]
        assert a1["context"]["dna"]["index"] >= 80


def test_scoring_unit_known_vs_new_device():
    prof = {"ops_count": 10, "amount": {"median": 15_000, "p95": 60_000, "min": 5_000, "max": 60_000},
            "hours": [0] * 24, "devices": [{"device_id": "iphone-saule", "name": "iPhone Сауле"}],
            "recipients": [], "fill": {}, "paths": []}
    prof["hours"][13] = 10
    known = dna_scoring.assess(prof, amount=40_000, device_id="iphone-saule", known_recipient=True, hour=13)
    new = dna_scoring.assess(prof, amount=850_000, device_id="new-pc", known_recipient=False,
                             recipient_external=True, recipient_bank="Kaspi", hour=3, pasted=True)
    assert known["index"] < new["index"] and new["index"] >= 80
