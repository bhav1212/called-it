"""Write the results into docs/index.html, and the bet on 2028 into bets/2025.csv."""

import csv
import json
from pathlib import Path

import backtest
import numpy as np

from called_it.core import RADARS, candidates, growth, load, pick, winners

ROOT = Path(__file__).resolve().parent.parent
BET = 2025
# OpenAlex's own names, with one typo put right.
TYPOS = {"Edcuational": "Educational"}


def tidy(name):
    for wrong, right in TYPOS.items():
        name = name.replace(wrong, right)
    return name


def write_bet(counts):
    lists = {radar: pick(counts, BET, radar) for radar in RADARS}
    names = dict(zip(counts.ids, counts.names, strict=True))
    (ROOT / "bets").mkdir(exist_ok=True)
    with open(ROOT / f"bets/{BET}.csv", "w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(["radar", "place", "topic", "name"])
        for radar, topics in lists.items():
            out.writerows([radar, place, topic, names[topic]] for place, topic in enumerate(topics, 1))


def pack_cutoff(counts, year):
    """What the page needs for one year. Topics are given by their row in the table."""
    rows = [int(row) for row in candidates(counts, year)]
    times = dict(zip(rows, np.exp(growth(counts, year)), strict=True))
    won = sorted((row for row in rows if counts.ids[row] in winners(counts, year)), key=lambda row: -times[row])
    lists, shown = {}, set(won)
    for radar in RADARS:
        ranking = [counts.ids.index(topic) for topic in pick(counts, year, radar, names=len(rows))]
        lists[radar] = {
            "named": ranking[: backtest.NAMES],
            "place": {row: ranking.index(row) + 1 for row in won},
        }
        shown.update(lists[radar]["named"])
    return {
        "candidates": len(rows),
        "totals": [int(total) for total in counts.papers[rows].sum(axis=0)],
        "chance": round(backtest.expected(counts, year), 1),
        "won": won,
        "times": {row: round(float(times[row]), 3) for row in sorted(shown)},
        "order": lists,
    }


def pack(counts):
    return {
        "years": counts.years,
        "topics": [[tidy(name), [int(n) for n in row]] for name, row in zip(counts.names, counts.papers, strict=True)],
        "cutoffs": {year: pack_cutoff(counts, year) for year in backtest.TEST},
        "bet": [counts.ids.index(topic) for topic in pick(counts, BET, "three-year growth")],
    }


def main():
    counts = load(backtest.DATA)
    write_bet(counts)
    page = (ROOT / "scripts/demo.html").read_text(encoding="utf-8")
    text = json.dumps(pack(counts), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (ROOT / "docs/index.html").write_text(page.replace("/*DATA*/null", text), encoding="utf-8")


if __name__ == "__main__":
    main()
