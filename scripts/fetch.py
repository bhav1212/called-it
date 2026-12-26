"""Download papers per topic and year from OpenAlex into data/topic-counts.csv. Five small requests, no key needed."""

import csv
import json
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
YEARS = range(2006, 2026)
TYPES = ("article", "conference-paper")
COMPUTER_SCIENCE = 17
# A reply holds at most 200 topics and the field has 264, so ask for its subfields in two halves.
HALVES = ("1700|1701|1702|1703|1704|1705|1706", "1707|1708|1709|1710|1711|1712")


def get(query):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(query)
    with urllib.request.urlopen(url, timeout=120) as reply:
        return json.load(reply)


def topic_counts(kind, get=get):
    found = {}
    for half in HALVES:
        reply = get(
            {
                "filter": f"publication_year:{YEARS[0]}-{YEARS[-1]},type:{kind},primary_topic.subfield.id:{half}",
                "group_by": "primary_topic.id,publication_year",
                "per_page": 200,
            }
        )
        added = sum(group["count"] for group in reply["group_by"])
        if added != reply["meta"]["count"]:
            raise ValueError(f"{kind}: the topics hold {added} papers, but OpenAlex counts {reply['meta']['count']}")
        for group in reply["group_by"]:
            topic = group["key"].rsplit("/", 1)[-1]
            years = {int(year["key"]): year["count"] for year in group["groups"]}
            if sum(years.values()) != group["count"]:
                raise ValueError(f"{topic}: the years don't add up to {group['count']}")
            found[topic] = (group["key_display_name"], years)
    return found


def main():
    table = {(topic, kind): found for kind in TYPES for topic, found in topic_counts(kind).items()}
    papers = sum(sum(years.values()) for _, years in table.values())
    filters = (
        f"publication_year:{YEARS[0]}-{YEARS[-1]},type:{'|'.join(TYPES)},primary_topic.field.id:{COMPUTER_SCIENCE}"
    )
    whole = get({"filter": filters, "per_page": 1, "select": "id"})["meta"]["count"]
    if papers != whole:
        raise ValueError(f"the table holds {papers} papers, but the field has {whole}")
    with open(DATA / "topic-counts.csv", "w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(["topic", "name", "type", *YEARS])
        for (topic, kind), (name, years) in sorted(table.items(), key=lambda row: (int(row[0][0][1:]), row[0][1])):
            out.writerow([topic, name, kind, *(years.get(year, 0) for year in YEARS)])
    about = {
        "source": "OpenAlex, https://openalex.org (CC0)",
        "fetched": datetime.now(UTC).isoformat("T", "seconds"),
        "filter": filters,
        "papers": papers,
    }
    (DATA / "about.json").write_text(json.dumps(about, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
