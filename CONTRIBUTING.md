# Contributing

New radars are welcome, including ones that lose.

```sh
uv sync
uv run ruff check . && uv run ruff format --check .
uv run pytest
uv run python scripts/build_demo.py   # after changing a radar or scripts/demo.html
```

Develop on `scripts/backtest.py --develop` and say how many versions you tried. The test years have been seen now, so a good score there is weaker evidence for a new radar than it was for the first six.

Don't change `bets/2025.csv`. It's a prediction.
