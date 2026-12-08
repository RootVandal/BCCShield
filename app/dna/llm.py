"""BCC Fraud DNA — optional AI opinion over the whole profile (both layers).

The rules always work, with or without an OpenAI key. With a key the LLM receives a compact summary of the two
layers (aggregates and the top fired rules, minimal personal data — no names, cards or phone numbers) and returns
a JSON opinion: likely role, confidence, arguments for and against, and a recommendation to the analyst. It is
shown as «мнение ИИ» and never changes the score. Cache, timeout and a clean fallback to None on any error.
"""
import hashlib
import json
import logging

from app.config import settings

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """Ты антифрод-аналитик казахстанского банка. Тебе дают обезличенную сводку по счёту клиента из
системы BCC Fraud DNA: два слоя — «Почерк» (как клиент действует относительно своей нормы) и «Денежный след»
(откуда приходят и куда уходят деньги, граф связей). Это НЕ приговор: твоя задача — помочь аналитику, не обвинять.
Запрещено использовать пол, национальность, язык, регион. Возраст — только как несоответствие дохода и оборота.
Ответь строго JSON без текста вокруг:
{"role": "normal|victim|drop|organizer|rented_card|unclear",
 "confidence": число 0..1,
 "for": ["доводы за подозрение, коротко"],
 "against": ["доводы против / смягчающие, коротко"],
 "recommendation_ru": "1-2 предложения аналитику по-русски",
 "recommendation_kk": "1-2 сөйлем қазақша"}"""

_cache: dict[str, dict] = {}


def _summary(card: dict) -> dict:
    """Compact, low-PII view of the Fraud DNA card for the model."""
    mt = card.get("money_trail", {})
    return {
        "age": card.get("age"),
        "handwriting_index": card.get("handwriting_index"),
        "money_trail_index": card.get("money_trail_index"),
        "likely_role_by_rules": card.get("role", {}).get("code"),
        "income_by_source": mt.get("income", {}).get("by_source"),
        "monthly_income": mt.get("income", {}).get("monthly"),
        "turnover": mt.get("turnover"),
        "outflow_by_category": mt.get("flows", {}).get("by_category"),
        "transit_ratio": mt.get("transit_ratio"),
        "senders": mt.get("counts", {}).get("senders"),
        "graph_risk": mt.get("graph", {}).get("risk_score"),
        "money_trail_rules": [r["code"] for r in mt.get("reasons", [])],
        "mitigations": [r["code"] for r in mt.get("mitigations", [])],
        "handwriting_anomalies": [r["param"] for r in (card.get("handwriting") or {}).get("rows", []) if r.get("anomaly")],
    }


def _key(summary: dict) -> str:
    return hashlib.sha256(json.dumps(summary, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


async def analyze(card: dict) -> dict | None:
    """Return the AI opinion for a Fraud DNA card, or None without a key / on any error."""
    if not settings.llm_enabled:
        return None
    summary = _summary(card)
    key = _key(summary)
    if key in _cache:
        return _cache[key]
    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.openai_api_key, timeout=12)
        resp = await client.chat.completions.create(
            model=settings.openai_llm_model, temperature=0, response_format={"type": "json_object"},
            messages=[{"role": "system", "content": SYSTEM_PROMPT},
                      {"role": "user", "content": json.dumps(summary, ensure_ascii=False)}],
        )
        data = json.loads(resp.choices[0].message.content)
        data["confidence"] = max(0.0, min(1.0, float(data.get("confidence", 0))))
        data.setdefault("for", [])
        data.setdefault("against", [])
        data["source"] = "llm"
        _cache[key] = data
        return data
    except Exception as e:  # network, quota, bad JSON — rules already stand on their own
        log.warning("Fraud DNA AI analysis failed: %s", e)
        return None
