# Rules, fixed before the results

Written on 26 December 2026, before any topic's counts were compared. The git history shows the order: rules, then data, then results.

**Question.** Standing in a past year, would simple signals from publication counts have picked the computing topics that grew most in the next three years?

## Data

- OpenAlex works per primary topic and publication year, 2006 to 2025, in the field computer science (17).
- Journal articles and conference papers, added together. The first draft of these rules counted articles only. A look at the totals per document type, before any topic was read, showed that OpenAlex files conference papers separately and that they are more than 40% of the two combined. Computing publishes much of its best work at conferences, so leaving them out would miss it. The articles-only result is reported next to the main one.

## The game

- A cutoff is a year T. A radar sees counts up to T and nothing later.
- Candidates are topics with at least 100 papers in T.
- It names 20 of them.
- Growth is the change in a topic's share of all candidate papers from T to T+3. Share, because the field and OpenAlex's coverage both grow.
- A hit is a named topic in the top 10% of candidates by that growth, rounded up.
- Chance is 20 topics drawn at random from the same candidates.
- Second measure: how many of the 20 lost share instead.

## Radars

Each ranks the candidates by one number, highest first. Ties go to the lower topic number. Growth rates are logs, with 1 added to each count so that an empty early year works.

1. Last year's growth, T-1 to T.
2. Three-year growth, T-3 to T.
3. Acceleration: last year's growth minus the growth of the year before.
4. Biggest: most papers in T.
5. Smallest: fewest papers in T.
6. Combined: a logistic regression on 1, 2, 3 and log size, each standardised within its year. For cutoff T it trains only on cutoffs whose outcome was known by then (T' + 3 <= T).

## Develop, then test once

- Cutoffs 2009 to 2016 are for development: the strength of the combined radar's regularisation is chosen there, and bugs are found there.
- Cutoffs 2017 to 2021 are the test. They are run once, after everything above is settled, and reported whatever they show, year by year.
- Before the test, check 2024 for a sudden drop in papers, which would mean the year isn't filled in yet.

## A bet on the future

After the test, every radar names 20 topics from cutoff 2025. That list can't be judged until 2028's papers are in.

## Settled in development

Added after running cutoffs 2009 to 2016 and before running any later one.

- Regularisation strength 10. Every strength tried, from 0.01 to a million, gave 61 to 66 hits out of 100 on cutoffs 2012 to 2016, so the choice hardly matters.
- 2024 shows no drop in papers (483,171, after 416,465 in 2023), so cutoff 2021 stays in the test.
