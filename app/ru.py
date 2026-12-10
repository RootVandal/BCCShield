"""Russian number agreement for user-facing strings (mirrors the `plural` helper in static/js/common.js).

forms = (one, few, many): plural(1, …) → one, plural(2, …) → few, plural(5, …) → many.
"""


def plural(n: float, forms: tuple[str, str, str]) -> str:
    a = abs(round(n)) % 100
    b = a % 10
    i = 2 if 10 < a < 20 else 0 if b == 1 else 1 if 2 <= b <= 4 else 2
    return forms[i]


def times(n: float) -> str:
    """«в 1 раз», «в 2 раза», «в 5 раз»."""
    return plural(n, ("раз", "раза", "раз"))


def people(n: float) -> str:
    """«1 человек», «2 человека», «5 человек»."""
    return plural(n, ("человек", "человека", "человек"))
