# Called It

![Status: alpha](https://img.shields.io/badge/status-alpha-205782)

Would simple research signals have spotted the computing topics that took off? A backtest on 20 years of papers.

[Try the demo](https://bhaveshjain.com/called-it)

![The 20 topics named at the end of 2017, and what happened by 2020](docs/demo.png)

## The result

Stand at the end of a past year. Name the 20 computing topics that will gain the most share of papers over the next three years, out of about 230. A hit is a topic that ends up in the fastest-growing tenth.

```text
                      2017  2018  2019  2020  2021   all
last year's growth      15    15    16    13     9    68
three-year growth       16    16    14    14    10    70
acceleration             5     4     1     0     3    13
biggest                  0     2     2     2     3     9
smallest                 4     3     1     0     1     9
combined                16    16    14     9     8    63
20 at random           2.0   2.0   2.0   2.0   2.0  10.1
```

- **Growth carries on.** Betting on whatever grew most over the last three years gets 70 of 100. Luck gets 10.
- **A trained model didn't help.** The combined radar learns from growth, acceleration and size, and does worse than three-year growth alone.
- **Speeding up is not a signal.** Acceleration does little better than luck.
- **Emergencies fool it.** In 2020 and 2021 the top two names were COVID-19 topics. Both then lost more than three quarters of their share.
- **Surprises get past it.** At the end of 2021 the topic that holds the most papers on large language models came 25th, so it wasn't named.

With journal articles only, three-year growth gets 68 and the combined radar 63.

## A bet on 2028

[bets/2025.csv](bets/2025.csv) holds what each radar names from the papers of 2025, saved on 26 December 2026. It can be judged once the papers of 2028 are in, during 2029. OpenAlex revises its counts and topics, so take the counts for both years on the same day.

## Run it

With Git and [uv](https://docs.astral.sh/uv/):

```sh
git clone https://github.com/bhav1212/called-it.git
cd called-it
uv run python scripts/backtest.py            # the test years, 2017 to 2021
uv run python scripts/backtest.py --develop  # the years used to build the method
```

The counts are in [data/topic-counts.csv](data/topic-counts.csv). `uv run python scripts/fetch.py` downloads today's, which will differ a little.

To try your own radar, write a function that gets a table ending at the cutoff year and returns one number per candidate, and add it to `RADARS` in [core.py](src/called_it/core.py):

```python
def two_years(past):
    now = past.years[-1]
    rows = candidates(past, now)
    return np.log((past.of(now)[rows] + 1) / (past.of(now - 2)[rows] + 1))
```

The table has no later years in it, so a radar can't look ahead by mistake. A test changes the future and checks that no radar notices.

## What to make of it

[RULES.md](RULES.md) was written before any topic's counts were compared. The method was settled on cutoffs 2009 to 2016, and the test years were run once after that.

The score still flatters every radar:

- **The topics come from hindsight.** OpenAlex drew up its topics around 2024, and sorts papers into them with a language model it introduced in October 2026. A list written in 2017 would have had other topics, including some that went nowhere. Only the bet on 2028 is free of this.
- **The years overlap.** Three-year growth names just 30 different topics in its 100 bets. Five good years are not five separate tests.
- **Development saw a little too much.** Cutoff 2016 is judged on papers from 2019, which nobody had in 2017 or 2018. It was only used to choose one setting of the combined radar, and that setting hardly mattered.
- **More papers isn't more importance.** Counts also move when OpenAlex adds a source or when a field starts publishing more.

## Related work

[Sealed bets on emerging research topics](https://arxiv.org/abs/2610.34245) (Gracia, 2026) sets out a stricter protocol for judging detectors like these, with lists sealed in advance, and applies it to PubMed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code: [MIT](LICENSE). Data: [OpenAlex](https://openalex.org), CC0.
