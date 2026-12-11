import csv
import hashlib
import json
from collections.abc import Iterable
from html.parser import HTMLParser
from typing import TextIO

from feedback_intelligence.csv_import import CSV_COLUMNS


class _JsonLdCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[str] = []
        self._inside = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._inside = tag == "script" and ("type", "application/ld+json") in attrs
        if self._inside:
            self.blocks.append("")

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._inside = False

    def handle_data(self, data: str) -> None:
        if self._inside:
            self.blocks[-1] += data


def extract_reviews(html: str, page_url: str) -> list[dict[str, str]]:
    """Return schema.org reviews from a page's JSON-LD as rows for the CSV importer."""
    collector = _JsonLdCollector()
    collector.feed(html)

    rows = []
    for block in collector.blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict):
            continue

        for review in data.get("review") or []:
            body = str(review.get("reviewBody", "")).strip()
            submitted_on = str(review.get("datePublished", ""))[:10]
            if not body or not submitted_on:
                continue

            # Stable across runs so the importer can skip reviews it already stored.
            digest = hashlib.sha256(f"{page_url}|{submitted_on}|{body}".encode()).hexdigest()
            rows.append(
                {
                    "external_id": f"web-{digest[:20]}",
                    "submitted_on": submitted_on,
                    "channel": "web",
                    "rating": str((review.get("reviewRating") or {}).get("ratingValue", "")),
                    "comment": body,
                }
            )
    return rows


def write_feedback_csv(rows: Iterable[dict[str, str]], output: TextIO) -> int:
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS)
    writer.writeheader()
    count = 0
    for row in rows:
        writer.writerow(row)
        count += 1
    return count
