import pytest
from fetch import topic_counts


def reply(total, topics):
    groups = [
        {
            "key": f"https://openalex.org/{topic}",
            "key_display_name": name,
            "count": sum(years.values()),
            "groups": [{"key": str(year), "count": count} for year, count in years.items()],
        }
        for topic, name, years in topics
    ]
    return {"meta": {"count": total}, "group_by": groups}


def test_the_two_halves_of_the_field_are_joined():
    replies = [reply(12, [("T1", "One", {2006: 5, 2007: 7})]), reply(3, [("T2", "Two", {2007: 3})])]
    got = topic_counts("article", get=lambda query: replies.pop(0))
    assert got == {"T1": ("One", {2006: 5, 2007: 7}), "T2": ("Two", {2007: 3})}


def test_a_reply_that_leaves_topics_out_is_an_error():
    with pytest.raises(ValueError, match="99"):
        topic_counts("article", get=lambda query: reply(99, [("T1", "One", {2006: 5})]))


def test_a_topic_that_leaves_years_out_is_an_error():
    short = reply(12, [("T1", "One", {2006: 5, 2007: 7})])
    short["group_by"][0]["groups"].pop()
    with pytest.raises(ValueError, match="T1"):
        topic_counts("article", get=lambda query: short)
