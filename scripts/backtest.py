"""Score every radar. `python scripts/backtest.py` runs the test years, `--develop` the earlier ones."""

import sys
from pathlib import Path

from called_it.core import NAMES, RADARS, candidates, chance, judge, load, pick, training_cutoffs, winners

DATA = Path(__file__).resolve().parent.parent / "data/topic-counts.csv"
DEVELOP = range(2009, 2017)
TEST = range(2017, 2022)


def run(counts, cutoffs):
    """Results per radar and cutoff. None where the combined radar has nothing to learn from yet."""

    def score(radar, cutoff):
        if radar == "combined" and not training_cutoffs(counts, cutoff):
            return None
        return judge(counts, cutoff, pick(counts, cutoff, radar))

    return {radar: [score(radar, cutoff) for cutoff in cutoffs] for radar in RADARS}


def odds(counts, cutoff):
    return chance(len(candidates(counts, cutoff)), len(winners(counts, cutoff)))


def expected(counts, cutoff):
    return sum(hits * p for hits, p in enumerate(odds(counts, cutoff)))


def lucky(counts, cutoff):
    """The fewest hits that at most one random list in twenty reaches."""
    p = odds(counts, cutoff)
    return next(hits for hits in range(NAMES + 1) if sum(p[hits:]) <= 0.05)


def show(counts, cutoffs, measure="hits"):
    lines = [f"{'':20}" + "".join(f"{cutoff:>6}" for cutoff in cutoffs) + "   all"]
    for radar, results in run(counts, cutoffs).items():
        values = [result and getattr(result, measure) for result in results]
        total = "" if None in values else sum(values)
        lines.append(f"{radar:20}" + "".join(f"{'-' if v is None else v:>6}" for v in values) + f"{total:>6}")
    if measure == "hits":
        by_chance = [expected(counts, cutoff) for cutoff in cutoffs]
        lines.append(f"{'20 at random':20}" + "".join(f"{v:>6.1f}" for v in by_chance) + f"{sum(by_chance):>6.1f}")
    return "\n".join(lines)


def main():
    cutoffs = DEVELOP if "--develop" in sys.argv else TEST
    both, articles = load(DATA), load(DATA, types=("article",))
    print("Hits out of 20", show(both, cutoffs), sep="\n")
    print("\nNamed, but lost share", show(both, cutoffs, "shrank"), sep="\n")
    print("\nHits out of 20, journal articles only", show(articles, cutoffs), sep="\n")
    print(f"\nOne random list in twenty gets {lucky(both, cutoffs[-1])} hits or more.")


if __name__ == "__main__":
    main()
