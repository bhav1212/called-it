import re
from pathlib import Path

import backtest
import numpy as np

from called_it.core import RADARS, candidates, load, pick

README = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")


def test_the_result_in_the_readme_is_what_the_code_gives():
    shown = re.search(r"```text\n(.*?)```", README, re.S).group(1)
    assert shown.rstrip() == backtest.show(load(backtest.DATA), backtest.TEST)


def test_the_other_numbers_in_the_readme():
    articles = backtest.run(load(backtest.DATA, types=("article",)), backtest.TEST)
    hits = {radar: sum(result.hits for result in results) for radar, results in articles.items()}
    assert f"three-year growth gets {hits['three-year growth']} and the combined radar {hits['combined']}" in README
    counts = load(backtest.DATA)
    named = {topic for year in backtest.TEST for topic in pick(counts, year, "three-year growth")}
    assert f"just {len(named)} different topics" in README


def test_the_example_radar_runs(monkeypatch):
    scope = {"np": np, "candidates": candidates}
    exec(re.search(r"```python\n(.*?)```", README, re.S).group(1), scope)
    monkeypatch.setitem(RADARS, "two years", scope["two_years"])
    assert len(pick(load(backtest.DATA), 2017, "two years")) == 20
