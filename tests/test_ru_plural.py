"""Russian number agreement — the backend helper (app/ru.py) and the browser one (static/js/common.js) agree."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from app import ru

ROOT = Path(__file__).resolve().parent.parent

TIMES = [(1, "раз"), (2, "раза"), (3, "раза"), (4, "раза"), (5, "раз"), (11, "раз"), (12, "раз"), (14, "раз"),
         (21, "раз"), (22, "раза"), (25, "раз"), (84, "раза"), (100, "раз"), (111, "раз")]
PEOPLE = [(1, "человек"), (2, "человека"), (4, "человека"), (5, "человек"), (12, "человек"), (22, "человека")]
DATIVE = [("Айдар", "Айдару"), ("Руслан", "Руслану"), ("Тимур", "Тимуру"), ("Сергей", "Сергею"),
          ("Динара", "Динаре"), ("Илья", "Илье"), ("Мария", "Марии"),
          ("Сауле", "Сауле"), ("Асель", "Асель"), ("Данияр", "Данияру")]


@pytest.mark.parametrize("n,word", TIMES)
def test_times(n, word):
    assert ru.times(n) == word


@pytest.mark.parametrize("n,word", PEOPLE)
def test_people(n, word):
    assert ru.people(n) == word


def test_plural_shape():
    assert ru.plural(0, ("раз", "раза", "раз")) == "раз"


def _node():
    return shutil.which("node")


@pytest.mark.skipif(not _node(), reason="node not installed")
def test_js_helpers_match():
    """Evaluate static/js/common.js's plural/times/people/dativeName and check they match the backend."""
    common = (ROOT / "static" / "js" / "common.js").read_text(encoding="utf-8")
    # take only the number-agreement helpers (common.js as a whole touches browser globals at load)
    block = common[common.index("function plural"):common.index("const fmt")]
    cases = {"times": [n for n, _ in TIMES], "people": [n for n, _ in PEOPLE], "dative": [n for n, _ in DATIVE]}
    script = block + "\nconst C=" + json.dumps(cases) + ";" + """
    const out = { times: C.times.map(times), people: C.people.map(people),
                  dative: """ + json.dumps([n for n, _ in DATIVE], ensure_ascii=False) + """.map(dativeName) };
    console.log(JSON.stringify(out));
    """
    res = subprocess.run([_node(), "-e", script], capture_output=True, text=True, encoding="utf-8")
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)
    assert out["times"] == [w for _, w in TIMES]
    assert out["people"] == [w for _, w in PEOPLE]
    assert out["dative"] == [w for _, w in DATIVE]
