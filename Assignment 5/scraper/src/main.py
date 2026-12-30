"""Entry point for the Books to Scrape scraper."""

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from pydantic import AwareDatetime, BaseModel, Field, HttpUrl, ValidationError, model_validator


START_URL = "https://books.toscrape.com/catalogue/page-1.html"
ROOT_DIR = Path(__file__).resolve().parents[1]
CACHE_DIR = ROOT_DIR / "cache"
OUTPUT_DIR = ROOT_DIR / "output"
USER_AGENT = "FadilImran-FlyRank-A9/1.0 (+https://github.com/FadilImran/Flyrank_Assignments)"
MAX_PAGES = 3
FAKE_URL = urljoin(START_URL, "stage-5-missing-book/index.html")


class PageError(Exception):
    """A page could not be fetched or parsed."""


class Book(BaseModel):
    title: str = Field(min_length=1)
    product_url: HttpUrl
    price_text: str = Field(pattern=r"^£[0-9]+[.][0-9]{2}$")
    price_gbp: float = Field(ge=0, allow_inf_nan=False)
    availability_text: str = Field(min_length=1)
    rating_text: str = Field(min_length=1)
    description: str | None = None
    source_page: HttpUrl
    fetched_at: AwareDatetime

    @model_validator(mode="before")
    @classmethod
    def normalize_price(cls, data):
        price = data.get("price_text")
        if isinstance(price, str):
            return {**data, "price_gbp": price.removeprefix("£")}
        return data


def save_json(filename, records):
    path = OUTPUT_DIR / filename
    content = json.dumps(records, indent=2, ensure_ascii=False, allow_nan=False)
    path.write_text(content + "\n", encoding="utf-8")


def download(url):
    for attempt in range(2):
        time.sleep(0.5)
        try:
            response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)
        except requests.Timeout:
            if attempt == 0:
                continue
            raise

        if response.status_code == 200:
            return response.content
        if attempt == 0 and 500 <= response.status_code < 600:
            continue
        raise PageError(f"HTTP {response.status_code}")


def fetch_page(url, cache_file, report):
    if url == FAKE_URL:
        raise PageError("HTTP 404 (simulated locally)")

    if cache_file.is_file():
        html = cache_file.read_bytes()
        report["cache_hits"] += 1
        print(f"CACHE HIT - {cache_file.name} - {len(html)} bytes")
        return html, cache_file.stat().st_mtime

    html = download(url)
    report["pages_fetched"] += 1
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_bytes(html)
    print(f"FETCH - {cache_file.name} - {len(html)} bytes")
    return html, cache_file.stat().st_mtime


def extract_book(book_url, source_page, report):
    slug = Path(urlparse(book_url).path).parent.name
    cache_file = CACHE_DIR / "books" / f"{slug}.html"
    if len(slug) > 80 and not cache_file.is_file():
        book_id = slug.rsplit("_", 1)[-1]
        cache_file = CACHE_DIR / "books" / f"book-{book_id}.html"
    html, saved_at = fetch_page(book_url, cache_file, report)
    soup = BeautifulSoup(html, "html.parser")
    product = soup.select_one("article.product_page .product_main")
    description = soup.select_one("article.product_page #product_description + p")
    if product is None:
        raise PageError("Missing product area")

    def required_text(selector):
        element = product.select_one(selector)
        if element is None:
            raise PageError(f"Missing {selector}")
        return element.get_text(" ", strip=True)

    rating_tag = product.select_one("p.star-rating")
    if rating_tag is None:
        raise PageError("Missing rating")
    rating = next((value for value in rating_tag["class"] if value != "star-rating"), "")
    fetched_at = datetime.fromtimestamp(saved_at, timezone.utc)

    return {
        "title": required_text("h1"),
        "product_url": book_url,
        "price_text": required_text(".price_color"),
        "availability_text": required_text(".availability"),
        "rating_text": rating,
        "description": description.get_text(strip=True) if description else None,
        "source_page": source_page,
        "fetched_at": fetched_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def log_failure(url, error, report, errors):
    report["failed_pages"] += 1
    errors.append({"url": url, "reason": str(error)})
    print(f"FAILED - {url} - {error}")


def main(test_failure=False):
    started = time.monotonic()
    report = {
        "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pages_fetched": 0,
        "cache_hits": 0,
        "valid_records": 0,
        "invalid_records": 0,
        "failed_pages": 0,
    }
    errors = []
    page_url = START_URL
    books = {}
    discovered = 0
    catalogue_pages = 0

    for page_number in range(1, MAX_PAGES + 1):
        cache_file = CACHE_DIR / f"catalogue-page-{page_number}.html"
        try:
            html, _ = fetch_page(page_url, cache_file, report)
            soup = BeautifulSoup(html, "html.parser")
            book_links = soup.select("article.product_pod h3 a[href]")
            if not book_links:
                raise PageError("No book links found")
        except (requests.RequestException, OSError, PageError, ValueError) as error:
            log_failure(page_url, error, report, errors)
            break
        catalogue_pages += 1

        for link in book_links:
            book_url = urljoin(page_url, link["href"])
            discovered += 1
            books.setdefault(book_url, page_url)

        if page_number == MAX_PAGES:
            break

        next_link = soup.select_one("li.next a[href]")

        if next_link is None:
            log_failure(page_url, PageError("Missing Next link"), report, errors)
            break

        page_url = urljoin(page_url, next_link["href"])

    print(
        f"catalogue_pages={catalogue_pages}, "
        f"discovered={discovered}, "
        f"unique_urls={len(books)}"
    )

    records = []
    if test_failure:
        books[FAKE_URL] = START_URL

    for book_url, source_page in books.items():
        try:
            raw = extract_book(book_url, source_page, report)
        except (requests.RequestException, OSError, PageError, ValueError) as error:
            log_failure(book_url, error, report, errors)
            continue
        try:
            book = Book.model_validate(raw)
        except ValidationError as error:
            report["invalid_records"] += 1
            errors.append({"record": raw, "reason": str(error)})
            continue
        records.append(book.model_dump(mode="json"))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_json("books.json", records)
    save_json("errors.json", errors)
    report["valid_records"] = len(records)
    report["duration_seconds"] = round(time.monotonic() - started, 3)
    save_json("run-report.json", report)

    if records:
        print(json.dumps(records[0], indent=2, ensure_ascii=False))
    print(f"detail_pages={len(records) + report['invalid_records']}")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-failure", action="store_true", help="Simulate one missing book locally")
    args = parser.parse_args()
    try:
        main(args.test_failure)
    except (requests.RequestException, OSError) as error:
        raise SystemExit(f"Scraper failed - {error}") from error
