"""Honest measurement of the keyword layer: false alarms on normal calls, detection on scam calls.

Runs every conversation from scenarios/eval/ through the same steps as analyzer.process_text
(find_matches -> keyword_score -> smooth), without the LLM and without the database.
Run `python -m app.eval` for a table.
"""
import json
import sys

from app.call_guard import keywords
from app.call_guard.analyzer import guess_scheme, level_of, smooth
from app.config import BASE_DIR

EVAL_DIR = BASE_DIR / "scenarios" / "eval"


def run_conversation(lines: list[str]) -> dict:
    """Final risk, level and guessed scheme of one call, as the keyword layer sees it."""
    categories: dict[str, float] = {}
    score = 0.0
    for line in lines:
        for m in keywords.find_matches(line.strip()):
            categories[m.category] = max(categories.get(m.category, 0), m.weight)
        score = round(smooth(score, keywords.keyword_score(categories)), 3)
    return {"risk": score, "level": level_of(score), "scheme": guess_scheme(categories)}


def _load(kind: str) -> list[dict]:
    return json.loads((EVAL_DIR / f"{kind}.json").read_text(encoding="utf-8"))


def evaluate() -> dict:
    items = []
    for kind in ("normal", "scam"):
        for conv in _load(kind):
            r = run_conversation(conv["lines"])
            items.append({"title": conv["title"], "kind": kind, "risk": r["risk"], "level": r["level"]})

    def count(kind: str, level: str) -> int:
        return sum(1 for i in items if i["kind"] == kind and i["level"] == level)

    n_normal = sum(1 for i in items if i["kind"] == "normal")
    n_scam = sum(1 for i in items if i["kind"] == "scam")
    nm, nh = count("normal", "medium"), count("normal", "high")
    sm, sh = count("scam", "medium"), count("scam", "high")
    return {
        "normal": {"total": n_normal, "alarms_medium": nm, "alarms_high": nh,
                   "rate": round((nm + nh) / n_normal, 3) if n_normal else 0.0},
        "scam": {"total": n_scam, "detected_high": sh, "detected_medium": sm,
                 "rate": round(sh / n_scam, 3) if n_scam else 0.0},
        "items": items,
    }


def evaluate_money_trail() -> dict:
    """BCC Fraud DNA «Денежный след»: detection per scenario and no false «high» on legitimate clients.

    Reseeds the configured database (deterministic, same as «Сбросить демо») and scores every money-trail demo
    client. A client counts as flagged when its index reaches `medium`; the goal is to catch the drop scenarios
    and keep every legitimate client out of «high».
    """
    from app.dna import money_trail
    from app.db import SessionLocal
    from app.models import Client
    from app.seed import seed

    # the scenario rule each demo client is meant to exercise (for the per-scenario column)
    own_rule = {"classic_drop": "classic_drop", "smurfing": "smurfing", "turnover_vs_income": "turnover_vs_income",
                "organizer": "organizer", "dormant_awakened": "dormant_awakened", "rented_card": "rented_card",
                "senders_are_victims": "senders_are_victims", "loan_then_forward": "loan_then_forward",
                "linked_to_caught": "linked_to_caught", "circular": "circular", "generic_purposes": "generic_purposes"}
    info = seed()
    rows = []
    with SessionLocal() as db:
        for d in info.get("money_trail_clients", []):
            c = db.get(Client, d["client_id"])
            mt = money_trail.assess(db, c)
            codes = {r["code"] for r in mt["reasons"]}
            rows.append({"scenario": d["scenario"], "name": c.name, "index": mt["index"], "level": mt["level"],
                         "legit": d["scenario"].startswith("legit"),
                         "own_rule_fired": own_rule.get(d["scenario"]) in codes if d["scenario"] in own_rule else None})
    drops = [r for r in rows if not r["legit"]]
    legit = [r for r in rows if r["legit"]]
    tp = sum(1 for r in drops if r["index"] >= money_trail.MEDIUM)
    fp = sum(1 for r in legit if r["index"] >= money_trail.MEDIUM)
    return {
        "rows": rows,
        "recall": round(tp / len(drops), 3) if drops else 0.0,
        "precision": round(tp / (tp + fp), 3) if tp + fp else 1.0,
        "legit_high": sum(1 for r in legit if r["level"] == "high"),
        "legit_above_low": sum(1 for r in legit if r["level"] != "low"),
        "drops_high": sum(1 for r in drops if r["level"] == "high"),
        "legit_total": len(legit), "drops_total": len(drops), "detected": tp,
    }


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = evaluate()
    print("== Звонки (слой ключевых фраз) ==")
    print(f"{'вид':<7} {'риск':>5}  {'уровень':<7} разговор")
    for i in sorted(res["items"], key=lambda x: (x["kind"], -x["risk"])):
        print(f"{i['kind']:<7} {i['risk']:>5.2f}  {i['level']:<7} {i['title']}")
    n, s = res["normal"], res["scam"]
    print()
    print(f"Обычные разговоры: {n['total']}, ложных тревог medium: {n['alarms_medium']}, "
          f"high: {n['alarms_high']}, доля ложных: {n['rate']:.1%}")
    print(f"Мошеннические: {s['total']}, распознано high: {s['detected_high']}, "
          f"только medium: {s['detected_medium']}, доля high: {s['rate']:.1%}")

    mt = evaluate_money_trail()
    print("\n== Fraud DNA · Денежный след (по демо-клиентам) ==")
    print(f"{'тип':<6} {'сценарий':<20} {'индекс':>6} {'уровень':<7} {'своё правило':<12} клиент")
    # «СХЕМА» = the account is used in a scheme (drop, transit, organiser, or a victim's «встречный кредит»)
    for r in sorted(mt["rows"], key=lambda x: (x["legit"], -x["index"])):
        own = "—" if r["own_rule_fired"] is None else ("да" if r["own_rule_fired"] else "НЕТ")
        print(f"{'ЛЕГАЛ' if r['legit'] else 'СХЕМА':<6} {r['scenario']:<20} {r['index']:>6} {r['level']:<7} {own:<12} {r['name']}")
    print()
    print(f"Денежный след: распознано дропов {mt['detected']}/{mt['drops_total']} (recall {mt['recall']:.0%}), "
          f"из них high: {mt['drops_high']}, precision {mt['precision']:.0%}, "
          f"легальных выше low: {mt['legit_above_low']}/{mt['legit_total']}")


if __name__ == "__main__":
    main()
