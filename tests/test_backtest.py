import backtest
import numpy as np
from test_core import noise

from called_it.core import RADARS


def test_every_radar_is_scored_in_every_year_it_can_run():
    table = backtest.run(noise(), range(2010, 2014))
    assert list(table) == list(RADARS)
    assert [result is None for result in table["combined"]] == [True, True, False, False]
    assert all(None not in results for radar, results in table.items() if radar != "combined")


def test_chance_is_the_average_of_a_random_draw():
    # 60 candidates, 6 winners, 20 names.
    assert np.isclose(backtest.expected(noise(), 2015), 2.0)


def test_luck_is_what_one_random_list_in_twenty_reaches():
    # With 60 candidates and 6 winners, 4 or more hits happen in about 9% of draws and 5 or more in 1.5%.
    assert backtest.lucky(noise(), 2015) == 5
