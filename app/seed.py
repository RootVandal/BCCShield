from app.db import SessionLocal, reset_db
from app.dna import profile as dna_profile
from app.graph import scoring
from app.graph.generator import generate
from app.models import Client

# BCC Fraud DNA: one known device per demo client (in production the bank app fingerprints the device). Saule's is
# the phone she always uses, so the "account takeover" demo (a new device at night) stands out against it.
SEED_DEVICES = {1: {"device_id": "iphone-saule", "name": "iPhone Сауле"}}


def seed(seed: int = 42) -> dict:
    reset_db()
    with SessionLocal() as db:
        info = generate(db, seed=seed)
        info["graph"] = scoring.compute(db)
        for c in db.query(Client).all():
            dev = SEED_DEVICES.get(c.id) or {"device_id": f"phone-{c.id}", "name": f"Телефон {c.name.split()[0]}"}
            c.device_id = dev["device_id"]
            dna_profile.build(db, c.id, seed_device=dev)
        db.commit()
    return info


if __name__ == "__main__":
    import json

    print(json.dumps(seed(), ensure_ascii=False, indent=2))
