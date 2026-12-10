"""BCC Fraud DNA — layer «Почерк» (handwriting): compare one operation with the client's profile, dimension by
dimension. Victim-protection layer: is the person acting like themselves, or under pressure / is it not them.

Each dimension yields a deviation probability (0..1) and a plain-language explanation in RU and KZ, in the same
spirit as app/risk/rules.py. The DNA index is the independent-probability combination of all dimensions
(0..100) and is deterministic: the same operation against the same profile always gives the same number.

Two numbers come out of here:
- `index` — the full picture (amount, device, recipient, time, navigation), shown in the UI and the report;
- `engine_prob` — only the dimensions that the point-based transfer rules do NOT already cover (device, personal
  time, navigation). It is combined with the rest of the transfer risk as an independent probability, so the
  amount and the recipient are never counted twice (`unusual_amount` and `new_recipient` already score those).

Honest limit: against social engineering (the client acts on their own phone, in daytime) device and time stay
normal, so DNA leans on amount/recipient and works together with the call context. Against an account takeover
(someone else logs in) device and time light up and DNA stops it on its own.
"""
from app import ru
from app.dna.profile import MIN_OPS


def _combine(probs: list[float]) -> float:
    p = 1.0
    for x in probs:
        p *= (1 - max(0.0, min(1.0, x)))
    return 1 - p


def _tg(x: float) -> str:
    return f"{round(x):,}".replace(",", " ") + " ₸"


def _active_window(hours: list[int]) -> tuple[str, str]:
    active = [h for h, n in enumerate(hours or []) if n]
    if not active:
        return "нет данных", "дерек жоқ"
    lo, hi = min(active), max(active)
    span = f"{lo:02d}:00–{(hi + 1) % 24:02d}:00" if lo != hi else f"около {lo:02d}:00"
    return f"обычно активность {span}", f"әдетте белсенділік {span}"


def _amount_row(prof: dict, amount: float) -> tuple[float, dict]:
    a = prof.get("amount") or {}
    med, p95 = a.get("median", 0), a.get("p95", 0)
    lo, hi = a.get("min", 0), p95
    normal_ru = f"{_tg(lo)} – {_tg(hi)}" if med else "нет данных"
    normal_kk = f"{_tg(lo)} – {_tg(hi)}" if med else "дерек жоқ"
    now_ru = now_kk = _tg(amount)
    prob = 0.0
    if med and amount > max(p95, 3 * med):
        ratio = amount / med
        prob = 0.6 if ratio >= 20 else 0.45 if ratio >= 10 else 0.3 if ratio >= 5 else 0.2
        now_ru = f"{_tg(amount)} — в {ratio:.0f} {ru.times(ratio)} больше обычной"
        now_kk = f"{_tg(amount)} — әдеттегіден {ratio:.0f} есе көп"
    return prob, {"param": "amount", "param_ru": "Сумма", "param_kk": "Сома", "normal_ru": normal_ru,
                  "normal_kk": normal_kk, "now_ru": now_ru, "now_kk": now_kk}


def _device_row(prof: dict, device_id: str | None, device_name: str | None) -> tuple[float, dict]:
    devices = prof.get("devices") or []
    names = ", ".join(d.get("name") or d["device_id"] for d in devices) or "нет данных"
    row = {"param": "device", "param_ru": "Устройство", "param_kk": "Құрылғы",
           "normal_ru": names, "normal_kk": names}
    if not device_id:
        row.update(now_ru="не определено", now_kk="анықталмады")
        return 0.0, row
    if any(d["device_id"] == device_id for d in devices):
        known = next(d for d in devices if d["device_id"] == device_id)
        row.update(now_ru=f"знакомое: {known.get('name') or device_id}", now_kk=f"таныс: {known.get('name') or device_id}")
        return 0.0, row
    label = device_name or "новое устройство"
    row.update(now_ru=f"новое: {label}", now_kk=f"жаңа: {label}")
    return 0.5, row


def _recipient_row(known: bool, bank: str | None, external: bool) -> tuple[float, dict]:
    row = {"param": "recipient", "param_ru": "Получатель", "param_kk": "Алушы",
           "normal_ru": "знакомые получатели", "normal_kk": "таныс алушылар"}
    if known:
        row.update(now_ru="знакомый получатель", now_kk="таныс алушы")
        return 0.0, row
    if external:
        row.update(now_ru=f"новая карта другого банка ({bank})", now_kk=f"басқа банктің жаңа картасы ({bank})")
        return 0.3, row
    row.update(now_ru="новый получатель", now_kk="жаңа алушы")
    return 0.15, row


def _time_row(prof: dict, hour: int) -> tuple[float, dict]:
    hours = prof.get("hours") or [0] * 24
    total = sum(hours)
    share = hours[hour] / total if total else 0.0
    wshare = sum(hours[(hour + d) % 24] for d in (-1, 0, 1)) / total if total else 0.0
    normal_ru, normal_kk = _active_window(hours)
    if wshare >= 0.15:
        prob = 0.0
    elif wshare >= 0.05:
        prob = 0.05
    elif wshare > 0:
        prob = 0.15
    else:
        prob = 0.25 if 0 <= hour < 6 else 0.15
    now_ru = f"{hour:02d}:00 · {round(share * 100)}% операций клиента в этот час"
    now_kk = f"{hour:02d}:00 · осы сағатта клиент операцияларының {round(share * 100)}%"
    return prob, {"param": "time", "param_ru": "Время", "param_kk": "Уақыт", "normal_ru": normal_ru,
                  "normal_kk": normal_kk, "now_ru": now_ru, "now_kk": now_kk}


def _nav_row(prof: dict, fill_seconds: float | None, pasted: bool, path: str | None) -> tuple[float, dict]:
    fill = prof.get("fill") or {}
    fmed = fill.get("median")
    normal = f"ввод вручную, ~{round(fmed)} сек" if fmed else "ввод вручную"
    probs, notes_ru, notes_kk = [], [], []
    if pasted:
        probs.append(0.15)
        notes_ru.append("реквизиты вставлены из буфера")
        notes_kk.append("деректемелер буферден қойылды")
    if fill_seconds is not None and fmed and fill_seconds < 0.4 * fmed:
        probs.append(0.1)
        notes_ru.append(f"форма заполнена за {fill_seconds:.0f} сек (обычно ~{round(fmed)})")
        notes_kk.append(f"форма {fill_seconds:.0f} сек ішінде толтырылды")
    known_paths = {p["path"] for p in (prof.get("paths") or [])}
    if path and known_paths and path not in known_paths:
        probs.append(0.1)
        notes_ru.append(f"непривычный путь по экранам: {path}")
        notes_kk.append(f"әдеттен тыс экран жолы: {path}")
    row = {"param": "navigation", "param_ru": "Навигация", "param_kk": "Навигация",
           "normal_ru": normal, "normal_kk": normal,
           "now_ru": ", ".join(notes_ru) or "как обычно", "now_kk": ", ".join(notes_kk) or "әдеттегідей"}
    return _combine(probs), row


# short labels for the "Не похоже на X" headline shown to the family
_ANOMALY_WORD = {"amount": ("сумма выше обычной", "сома әдеттегіден жоғары"),
                 "device": ("новое устройство", "жаңа құрылғы"),
                 "recipient": ("новый получатель", "жаңа алушы"),
                 "time": ("непривычное время", "әдеттен тыс уақыт"),
                 "navigation": ("вставка реквизитов", "деректемелерді қою")}


def assess(prof: dict, *, amount: float, device_id: str | None = None, device_name: str | None = None,
           known_recipient: bool = True, recipient_bank: str | None = None, recipient_external: bool = False,
           hour: int = 12, fill_seconds: float | None = None, pasted: bool = False, path: str | None = None,
           kind: str = "transfer", first_name: str = "клиента") -> dict:
    """Compare one operation with the profile dict (app.dna.profile.as_dict)."""
    ops_count = prof.get("ops_count", 0)
    enough = ops_count >= MIN_OPS

    p_amount, r_amount = _amount_row(prof, amount)
    p_device, r_device = _device_row(prof, device_id, device_name)
    p_recipient, r_recipient = _recipient_row(known_recipient, recipient_bank, recipient_external)
    p_time, r_time = _time_row(prof, hour)
    p_nav, r_nav = _nav_row(prof, fill_seconds, pasted, path)

    rows, probs = [], {}
    # a deposit closure keeps the money with the client: amount range and "recipient" say nothing about it
    if kind != "deposit":
        rows += [r_amount, r_recipient]
        probs.update(amount=p_amount, recipient=p_recipient)
    rows += [r_device, r_time, r_nav]
    probs.update(device=p_device, time=p_time, navigation=p_nav)

    for r in rows:
        r["prob"] = round(probs[r["param"]], 3)
        r["anomaly"] = probs[r["param"]] > 0

    # device + personal time + navigation feed the transfer risk (amount and recipient are owned by the rules).
    # The time deviation counts towards the score only from a NEW device: an unusual hour on the client's own phone
    # is the client themselves (and the honest limit — social engineering looks normal), while a new device at an
    # unusual hour is an account takeover. On the display index the full time deviation is always shown.
    engine_time = p_time if p_device > 0 else 0.0
    engine_prob = round(_combine([p_device, engine_time, p_nav]), 3) if enough else 0.0
    index = round(_combine(list(probs.values())) * 100) if enough else None

    headline = None
    if enough:
        words = [_ANOMALY_WORD[r["param"]] for r in rows if r["anomaly"] and r["param"] in _ANOMALY_WORD]
        if words:
            ru = ", ".join(w[0] for w in words)
            kk = ", ".join(w[1] for w in words)
            headline = {"ru": f"Цифровой почерк: не похоже на {first_name} — {ru}",
                        "kk": f"Цифрлық қолтаңба: {first_name} әдетіне ұқсамайды — {kk}"}

    return {"index": index, "enough_history": enough, "ops_count": ops_count,
            "engine_prob": engine_prob if kind == "transfer" else 0.0, "headline": headline, "rows": rows,
            "note": None if enough else {"ru": f"Мало истории операций ({ops_count}): цифровой почерк ещё не построен",
                                         "kk": f"Операция тарихы аз ({ops_count}): цифрлық қолтаңба әлі жоқ"}}
