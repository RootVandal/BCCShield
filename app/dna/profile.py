"""BCC Fraud DNA — the client's "financial handwriting".

The profile is one row per client, learnt only from their own clean history: completed operations that were not
rejected by the family, not staged as a decoy and not flagged as fraud. Statistical dimensions (amounts, hours,
frequent recipients) are recomputed from the transfer history every time; device, form-fill and navigation
samples are accumulated from each operation's behaviour (they are not stored on the transfers), so the profile
preserves what it already learnt and merges in the latest operation.
"""
from collections import Counter
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Account, BehaviorProfile, Transfer

MIN_OPS = 3  # below this the index is not shown ("мало истории")
TOP_RECIPIENTS = 8
TOP_PATHS = 6


def _account_of(db: Session, client_id: int) -> Account | None:
    return db.query(Account).filter_by(client_id=client_id).first()


def _clean_outgoing(db: Session, acc_id: int) -> list[Transfer]:
    """Outgoing operations fit to learn from: completed, not a false positive, not a decoy."""
    rows = db.query(Transfer).filter(Transfer.from_account_id == acc_id, Transfer.status == "completed").all()
    return [t for t in rows if not t.false_positive and not (t.context or {}).get("decoy")]


def _percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))]


def _median(sorted_vals: list[float]) -> float:
    n = len(sorted_vals)
    if n == 0:
        return 0.0
    mid = n // 2
    return sorted_vals[mid] if n % 2 else (sorted_vals[mid - 1] + sorted_vals[mid]) / 2


def build(db: Session, client_id: int, *, op: dict | None = None, seed_device: dict | None = None) -> BehaviorProfile:
    """Recompute the statistical dimensions from history and merge in a device / fill / path sample.

    `op`: {"device_id", "device_name", "fill_seconds", "path"} of the operation just completed (optional).
    `seed_device`: {"device_id", "name"} to register as known from the start (demo seeding).
    """
    acc = _account_of(db, client_id)
    prof = db.get(BehaviorProfile, client_id)
    if not prof:
        prof = BehaviorProfile(client_id=client_id, devices=[], recipients=[], hours=[0] * 24, paths=[], fill={})
        db.add(prof)

    hist = _clean_outgoing(db, acc.id) if acc else []
    # amounts: transfers and cash (a deposit closure is the whole deposit, it says nothing about the usual range)
    amounts = sorted(t.amount for t in hist if (t.kind or "transfer") != "deposit")
    prof.ops_count = len(amounts)
    if amounts:
        prof.amount = {"median": _median(amounts), "p95": _percentile(amounts, 0.95),
                       "min": amounts[0], "max": amounts[-1], "mean": round(sum(amounts) / len(amounts))}
    else:
        prof.amount = {}

    hours = [0] * 24
    for t in hist:
        hours[t.created_at.hour] += 1
    prof.hours = hours

    rc = Counter(t.to_account_id for t in hist if (t.kind or "transfer") == "transfer")
    prof.recipients = [{"account_id": aid, "count": n} for aid, n in rc.most_common(TOP_RECIPIENTS)]

    # devices / fill / paths are not on the transfers — keep what we learnt and merge the new sample
    devices = list(prof.devices or [])
    for d in (seed_device, {"device_id": (op or {}).get("device_id"), "name": (op or {}).get("device_name")} if op else None):
        if d and d.get("device_id") and not any(x["device_id"] == d["device_id"] for x in devices):
            devices.append({"device_id": d["device_id"], "name": d.get("name") or d["device_id"],
                            "first_seen": datetime.now().isoformat(timespec="seconds")})
    prof.devices = devices

    if op and op.get("fill_seconds") is not None:
        cur = prof.fill or {}
        samples = int(cur.get("samples", 0)) + 1
        # running median kept cheap: blend the stored median with the new sample (demo-grade, deterministic enough)
        prev = cur.get("median")
        med = float(op["fill_seconds"]) if prev is None else round((prev * (samples - 1) + float(op["fill_seconds"])) / samples, 1)
        prof.fill = {"median": med, "samples": samples}

    if op and op.get("path"):
        paths = Counter({p["path"]: p["count"] for p in (prof.paths or [])})
        paths[op["path"]] += 1
        prof.paths = [{"path": p, "count": n} for p, n in paths.most_common(TOP_PATHS)]

    prof.updated_at = datetime.now()
    db.flush()
    return prof


def get(db: Session, client_id: int) -> BehaviorProfile:
    """The stored profile, building it from current history if it does not exist yet."""
    return db.get(BehaviorProfile, client_id) or build(db, client_id)


def as_dict(db: Session, prof: BehaviorProfile) -> dict:
    """Profile for the API / analyst, with recipient names resolved."""
    recipients = []
    for r in prof.recipients or []:
        acc = db.get(Account, r["account_id"])
        if acc:
            recipients.append({"account_id": acc.id, "name": acc.owner_name, "bank": acc.bank,
                               "card": acc.card_mask, "count": r["count"]})
    return {"client_id": prof.client_id, "ops_count": prof.ops_count, "enough_history": prof.ops_count >= MIN_OPS,
            "amount": prof.amount or {}, "hours": prof.hours or [0] * 24, "devices": prof.devices or [],
            "recipients": recipients, "fill": prof.fill or {}, "paths": prof.paths or [],
            "updated_at": prof.updated_at}
