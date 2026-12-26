"""Name 20 topics using only the past, then check them against what happened. See RULES.md."""

import csv
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

NAMES = 20
HORIZON = 3
MIN_PAPERS = 100
TOP = 0.1
FIRST_CUTOFF = 2009
RIDGE = 10.0


@dataclass(frozen=True)
class Counts:
    """Papers per topic (rows) and year (columns)."""

    ids: list[str]
    names: list[str]
    years: list[int]
    papers: np.ndarray

    def of(self, year: int) -> np.ndarray:
        if year not in self.years:
            raise ValueError(f"no counts for {year}")
        return self.papers[:, self.years.index(year)]

    def until(self, year: int) -> "Counts":
        """The same table as someone in that year would have seen it."""
        keep = [y for y in self.years if y <= year]
        return Counts(self.ids, self.names, keep, self.papers[:, : len(keep)])


def load(path: Path, types: Sequence[str] = ("article", "conference-paper")) -> Counts:
    with open(path, encoding="utf-8", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["type"] in types]
    years = [int(key) for key in rows[0] if key.isdigit()]
    names = {row["topic"]: row["name"] for row in rows}
    place = {topic: i for i, topic in enumerate(names)}
    papers = np.zeros((len(names), len(years)))
    for row in rows:
        papers[place[row["topic"]]] += [int(row[str(year)]) for year in years]
    return Counts(list(names), list(names.values()), years, papers)


def candidates(counts: Counts, cutoff: int) -> np.ndarray:
    return np.flatnonzero(counts.of(cutoff) >= MIN_PAPERS)


def _change(counts: Counts, rows: np.ndarray, start: int, end: int, add: int) -> np.ndarray:
    """Log change in each topic's share of the papers in these rows."""
    before, after = counts.of(start)[rows] + add, counts.of(end)[rows] + add
    with np.errstate(divide="ignore"):
        return np.log(after / after.sum()) - np.log(before / before.sum())


def growth(counts: Counts, cutoff: int) -> np.ndarray:
    """What happened next, for each candidate: the log change in share over three years."""
    return _change(counts, candidates(counts, cutoff), cutoff, cutoff + HORIZON, add=0)


def _best(counts: Counts, rows: np.ndarray, scores: np.ndarray, names: int) -> list[str]:
    order = sorted(range(len(rows)), key=lambda i: (-scores[i], int(counts.ids[rows[i]][1:])))
    return [counts.ids[rows[i]] for i in order[:names]]


def winners(counts: Counts, cutoff: int) -> set[str]:
    rows = candidates(counts, cutoff)
    return set(_best(counts, rows, growth(counts, cutoff), math.ceil(len(rows) * TOP)))


# Radars. Each gets a table that ends at the cutoff year, so it can't look ahead.


def last_year(past: Counts) -> np.ndarray:
    now = past.years[-1]
    return _change(past, candidates(past, now), now - 1, now, add=1)


def three_years(past: Counts) -> np.ndarray:
    now = past.years[-1]
    return _change(past, candidates(past, now), now - 3, now, add=1)


def acceleration(past: Counts) -> np.ndarray:
    now = past.years[-1]
    return last_year(past) - _change(past, candidates(past, now), now - 2, now - 1, add=1)


def size(past: Counts) -> np.ndarray:
    now = past.years[-1]
    return np.log(past.of(now)[candidates(past, now)])


def _features(past: Counts) -> np.ndarray:
    columns = np.column_stack([last_year(past), three_years(past), acceleration(past), size(past)])
    spread = columns.std(axis=0)
    return (columns - columns.mean(axis=0)) / np.where(spread > 0, spread, 1)


def training_cutoffs(past: Counts, cutoff: int) -> list[int]:
    return [year for year in range(FIRST_CUTOFF, cutoff - HORIZON + 1) if year - 3 in past.years]


def fit(x: np.ndarray, y: np.ndarray, ridge: float) -> np.ndarray:
    """Logistic regression by Newton's method. The first weight is the intercept, which isn't shrunk."""
    x = np.column_stack([np.ones(len(x)), x])
    penalty = np.diag([0.0] + [ridge] * (x.shape[1] - 1))
    weights = np.zeros(x.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-x @ weights))
        step = np.linalg.solve((x.T * (p * (1 - p))) @ x + penalty, x.T @ (y - p) - penalty @ weights)
        weights += step
        if np.abs(step).max() < 1e-9:
            break
    return weights


def learn(past: Counts, ridge: float = RIDGE) -> np.ndarray:
    now = past.years[-1]
    cutoffs = training_cutoffs(past, now)
    if not cutoffs:
        raise ValueError(f"no outcome is known by {now}, so there is nothing to learn from")
    x, y = [], []
    for year in cutoffs:
        won = winners(past, year)
        x.append(_features(past.until(year)))
        y += [past.ids[row] in won for row in candidates(past, year)]
    return fit(np.vstack(x), np.array(y, dtype=float), ridge)


def combined(past: Counts, ridge: float = RIDGE) -> np.ndarray:
    weights = learn(past, ridge)
    return weights[0] + _features(past) @ weights[1:]


RADARS = {
    "last year's growth": last_year,
    "three-year growth": three_years,
    "acceleration": acceleration,
    "biggest": size,
    "smallest": lambda past: -size(past),
    "combined": combined,
}


def pick(counts: Counts, cutoff: int, radar: str, names: int = NAMES) -> list[str]:
    past = counts.until(cutoff)
    return _best(past, candidates(past, cutoff), RADARS[radar](past), names)


@dataclass(frozen=True)
class Result:
    hits: int
    shrank: int


def judge(counts: Counts, cutoff: int, named: Sequence[str]) -> Result:
    won = winners(counts, cutoff)
    change = dict(zip((counts.ids[row] for row in candidates(counts, cutoff)), growth(counts, cutoff), strict=True))
    return Result(hits=sum(topic in won for topic in named), shrank=sum(bool(change[topic] < 0) for topic in named))


def chance(candidates: int, winners: int, names: int = NAMES) -> list[float]:
    """The probability of 0, 1, 2, ... hits when the names are drawn at random."""
    ways = math.comb(candidates, names)
    return [math.comb(winners, k) * math.comb(candidates - winners, names - k) / ways for k in range(names + 1)]
