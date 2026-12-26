import numpy as np
import pytest

from called_it.core import (
    RADARS,
    Counts,
    candidates,
    chance,
    fit,
    growth,
    judge,
    load,
    pick,
    training_cutoffs,
    winners,
)


def make(rows, first=2006):
    papers = np.array(rows, dtype=float)
    ids = [f"T{i}" for i in range(1, len(rows) + 1)]
    return Counts(ids, [f"Topic {i}" for i in ids], list(range(first, first + papers.shape[1])), papers)


def noise(topics=60, years=20, seed=1):
    """Topics that wander at random, all large enough to be candidates."""
    steps = np.random.default_rng(seed).normal(0, 0.2, (topics, years))
    return make(np.round(np.exp(steps.cumsum(axis=1)) * 1000) + 100)


def test_a_candidate_needs_100_papers_in_the_cutoff_year():
    counts = make([[500, 99], [0, 100], [0, 101]])
    assert candidates(counts, 2007).tolist() == [1, 2]


def test_growth_is_the_change_in_share_among_the_candidates():
    # Year 2006: 100 + 300 = 400. Year 2009: 400 + 400 = 800. The third topic is too small to count.
    counts = make([[100, 0, 0, 400], [300, 0, 0, 400], [50, 0, 0, 9000]])
    assert np.exp(growth(counts, 2006)) == pytest.approx([2.0, 2 / 3])


def test_winners_are_the_top_tenth_rounded_up():
    counts = make([[100, 0, 0, 100 + i] for i in range(11)])
    assert winners(counts, 2006) == {"T10", "T11"}


def test_a_view_of_the_past_has_no_later_years():
    past = noise().until(2015)
    assert past.years[-1] == 2015
    assert past.papers.shape[1] == 10
    with pytest.raises(ValueError):
        past.of(2016)


@pytest.mark.parametrize("radar", RADARS)
def test_changing_the_future_never_changes_what_a_radar_names(radar):
    counts = noise()
    other = Counts(counts.ids, counts.names, counts.years, counts.papers.copy())
    other.papers[:, counts.years.index(2016) :] = np.random.default_rng(9).integers(100, 9999, (60, 10))
    assert pick(counts, 2015, radar) == pick(other, 2015, radar)


def test_each_simple_radar_ranks_by_its_own_number():
    #                 2012 2013 2014 2015
    counts = make(
        [
            [1000, 1000, 1000, 1000],  # the biggest
            [100, 400, 450, 500],  # the most growth in three years
            [400, 400, 300, 450],  # the most growth last year, after a fall
            [110, 110, 110, 110],  # the smallest
        ],
        first=2012,
    )
    first = {radar: pick(counts, 2015, radar, names=1)[0] for radar in RADARS if radar != "combined"}
    assert first == {
        "last year's growth": "T3",
        "three-year growth": "T2",
        "acceleration": "T3",
        "biggest": "T1",
        "smallest": "T4",
    }


def test_acceleration_is_growth_minus_the_growth_before():
    # T1 grows faster, but it already did the year before. T2 has just started.
    counts = make([[100, 200, 400, 900], [300, 300, 300, 600]], first=2012)
    assert pick(counts, 2015, "last year's growth", names=1) == ["T1"]
    assert pick(counts, 2015, "acceleration", names=1) == ["T2"]


def test_ties_go_to_the_lower_topic_number():
    counts = Counts(["T10", "T9", "T100"], ["a", "b", "c"], [2006], np.array([[200.0], [200.0], [200.0]]))
    assert pick(counts, 2006, "biggest", names=3) == ["T9", "T10", "T100"]


def test_the_combined_radar_trains_only_on_outcomes_known_by_the_cutoff():
    assert training_cutoffs(noise(), 2014) == [2009, 2010, 2011]


def test_the_combined_radar_needs_a_past_to_learn_from():
    with pytest.raises(ValueError, match="no outcome is known"):
        pick(noise(), 2011, "combined")


def test_the_combined_radar_finds_a_pattern_that_repeats():
    # Fast topics stay fast for the whole period, so past growth gives the winners away.
    speed = np.linspace(-0.05, 0.05, 60)[:, None]
    counts = make(np.round(np.exp(speed * np.arange(20)) * 5000))
    assert winners(counts, 2015) <= set(pick(counts, 2015, "combined"))


def test_judge_counts_hits_and_topics_that_lost_share():
    counts = make([[100, 0, 0, 100 + 50 * i] for i in range(20)])
    result = judge(counts, 2006, ["T20", "T19", "T18", "T1"])
    assert (result.hits, result.shrank) == (2, 1)


def test_chance_matches_a_draw_worked_out_by_hand():
    # Drawing 2 of 4 topics, 2 of them winners: 1/6 none, 4/6 one, 1/6 both.
    assert chance(candidates=4, winners=2, names=2) == pytest.approx([1 / 6, 4 / 6, 1 / 6])


def test_load_adds_up_document_types(tmp_path):
    file = tmp_path / "counts.csv"
    file.write_text("topic,name,type,2006,2007\nT1,One,article,5,6\nT1,One,conference-paper,1,2\nT2,Two,article,7,0\n")
    both, articles = load(file), load(file, types=("article",))
    assert both.papers.tolist() == [[6, 8], [7, 0]]
    assert articles.papers.tolist() == [[5, 6], [7, 0]]
    assert both.names == ["One", "Two"]


def test_no_small_step_improves_the_fitted_weights():
    rng = np.random.default_rng(3)
    x = rng.normal(size=(200, 2))
    y = (x[:, 0] + rng.normal(size=200) > 1).astype(float)

    def loss(weights):
        score = weights[0] + x @ weights[1:]
        return np.sum(np.logaddexp(0, score) - y * score) + 10 / 2 * np.sum(weights[1:] ** 2)

    best = fit(x, y, ridge=10)
    for step in np.vstack([np.eye(3), -np.eye(3)]) * 0.01:
        assert loss(best) < loss(best + step)
