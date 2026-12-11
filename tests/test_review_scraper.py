import io
import json

from feedback_intelligence.csv_import import parse_feedback_csv
from feedback_intelligence.review_scraper import extract_reviews, write_feedback_csv

PAGE_URL = "https://example.test/product/1"


def page_with(data: object) -> str:
    return (
        "<html><head>"
        '<script type="application/ld+json">' + json.dumps(data) + "</script>"
        "<script>var ignored = 1;</script>"
        "</head><body><p>Not a review</p></body></html>"
    )


PRODUCT = {
    "@type": "Product",
    "review": [
        {
            "datePublished": "2022-07-22",
            "reviewBody": " Absolutely delicious, \"really\". ",
            "reviewRating": {"ratingValue": "5"},
        },
        {"datePublished": "2022-08-01", "reviewBody": "No rating given."},
        {"datePublished": "2022-08-02", "reviewBody": "   "},
    ],
}


def test_extracts_reviews_from_json_ld() -> None:
    rows = extract_reviews(page_with(PRODUCT), PAGE_URL)

    assert [(r["submitted_on"], r["rating"], r["comment"]) for r in rows] == [
        ("2022-07-22", "5", 'Absolutely delicious, "really".'),
        ("2022-08-01", "", "No rating given."),
    ]
    assert all(r["channel"] == "web" for r in rows)


def test_external_id_is_stable_and_depends_on_the_page() -> None:
    first = extract_reviews(page_with(PRODUCT), PAGE_URL)
    again = extract_reviews(page_with(PRODUCT), PAGE_URL)
    other = extract_reviews(page_with(PRODUCT), "https://example.test/product/2")

    assert [r["external_id"] for r in first] == [r["external_id"] for r in again]
    assert first[0]["external_id"] != other[0]["external_id"]


def test_ignores_invalid_or_unrelated_json_ld() -> None:
    html = '<script type="application/ld+json">{broken</script>' + page_with([1, 2])

    assert extract_reviews(html, PAGE_URL) == []


def test_written_csv_is_accepted_by_the_importer() -> None:
    output = io.StringIO(newline="")
    count = write_feedback_csv(extract_reviews(page_with(PRODUCT), PAGE_URL), output)
    output.seek(0)

    result = parse_feedback_csv(output)

    assert count == 2
    assert result.rejected == []
    assert [row.rating for _, row in result.accepted] == [5, None]
