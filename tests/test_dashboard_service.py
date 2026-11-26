from feedback_intelligence.dashboard_service import (
    TOPIC_CATEGORIES,
    compare_topic_percentages,
    topic_percentages,
)


def make_counts(total: int, delivery: int) -> dict[str, int]:
    counts = dict.fromkeys(TOPIC_CATEGORIES, 0)
    counts.update(total=total, delivery=delivery, support=total - delivery)
    return counts


def test_topic_change_uses_percentage_points() -> None:
    first = make_counts(total=5, delivery=2)
    second = make_counts(total=6, delivery=3)

    assert topic_percentages(first)["delivery"] == 40.0
    assert topic_percentages(second)["delivery"] == 50.0
    assert topic_percentages(second)["product"] == 0.0
    assert compare_topic_percentages(first, second) == {
        "delivery": 10.0,
        "support": -10.0,
        "product": 0.0,
        "pending_review": 0.0,
        "unclassified": 0.0,
    }


def test_empty_period_has_no_percentages_or_change() -> None:
    empty = make_counts(total=0, delivery=0)
    populated = make_counts(total=5, delivery=2)

    assert topic_percentages(empty) == dict.fromkeys(TOPIC_CATEGORIES)
    assert compare_topic_percentages(empty, populated) is None
    assert compare_topic_percentages(populated, empty) is None
