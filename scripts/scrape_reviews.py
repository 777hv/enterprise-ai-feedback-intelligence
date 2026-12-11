"""Download public product reviews from web-scraping.dev and save them as an importable CSV.

web-scraping.dev is a sandbox built for scraping practice; its robots.txt asks for a 2-second delay.
"""

import argparse
import time
from pathlib import Path
from urllib.request import Request, urlopen

from feedback_intelligence.review_scraper import extract_reviews, write_feedback_csv

BASE_URL = "https://web-scraping.dev/product/{}"
CRAWL_DELAY_SECONDS = 2
USER_AGENT = "feedback-intelligence-portfolio-scraper/0.1"


def fetch(url: str) -> str:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=15) as response:
        return response.read().decode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=int, default=1, help="First product id.")
    parser.add_argument("--last", type=int, default=5, help="Last product id.")
    parser.add_argument("--output", type=Path, default=Path("data/scraped/reviews.csv"))
    args = parser.parse_args()

    rows = []
    for product_id in range(args.first, args.last + 1):
        if product_id > args.first:
            time.sleep(CRAWL_DELAY_SECONDS)
        url = BASE_URL.format(product_id)
        page_rows = extract_reviews(fetch(url), url)
        print(f"{url}: {len(page_rows)} reviews")
        rows.extend(page_rows)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as output:
        count = write_feedback_csv(rows, output)
    print(f"Saved {count} reviews to {args.output}")


if __name__ == "__main__":
    main()
