"""Entry point for the Books to Scrape scraper."""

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


def fetch_page(url, cache_file):
    if cache_file.is_file():
        html = cache_file.read_bytes()
        print(f"CACHE HIT - {cache_file.name} - {len(html)} bytes")
        return html, cache_file.stat().st_mtime

    time.sleep(0.5)
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)

    if response.status_code != 200:
        raise SystemExit(f"Failed to fetch {url} - HTTP {response.status_code}")

    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_bytes(response.content)
    print(f"FETCH - {cache_file.name} - {len(response.content)} bytes")
    return response.content, cache_file.stat().st_mtime


def extract_book(book_url, source_page):
    slug = Path(urlparse(book_url).path).parent.name
    cache_file = CACHE_DIR / "books" / f"{slug}.html"
    html, saved_at = fetch_page(book_url, cache_file)
    soup = BeautifulSoup(html, "html.parser")
    product = soup.select_one("article.product_page .product_main")
    description = soup.select_one("article.product_page #product_description + p")
    rating_classes = product.select_one("p.star-rating")["class"]
    rating = next(value for value in rating_classes if value != "star-rating")
    fetched_at = datetime.fromtimestamp(saved_at, timezone.utc)

    return {
        "title": product.select_one("h1").get_text(strip=True),
        "product_url": book_url,
        "price_text": product.select_one(".price_color").get_text(strip=True),
        "availability_text": product.select_one(".availability").get_text(" ", strip=True),
        "rating_text": rating,
        "description": description.get_text(strip=True) if description else None,
        "source_page": source_page,
        "fetched_at": fetched_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main():
    page_url = START_URL
    books = {}
    discovered = 0
    catalogue_pages = 0

    for page_number in range(1, MAX_PAGES + 1):
        cache_file = CACHE_DIR / f"catalogue-page-{page_number}.html"
        html, _ = fetch_page(page_url, cache_file)
        soup = BeautifulSoup(html, "html.parser")
        catalogue_pages += 1

        book_links = soup.select("article.product_pod h3 a[href]")

        for link in book_links:
            book_url = urljoin(page_url, link["href"])
            discovered += 1
            books.setdefault(book_url, page_url)

        if page_number == MAX_PAGES:
            break

        next_link = soup.select_one("li.next a[href]")

        if next_link is None:
            raise SystemExit(f"Missing Next Link on catalogue page {page_number}")

        page_url = urljoin(page_url, next_link["href"])

    print(
        f"catalogue_pages={catalogue_pages}, "
        f"discovered={discovered}, "
        f"unique_urls={len(books)}"
    )

    records = []
    errors = []
    for book_url, source_page in books.items():
        raw = extract_book(book_url, source_page)
        try:
            book = Book.model_validate(raw)
        except ValidationError as error:
            errors.append({"record": raw, "reason": str(error)})
            continue
        records.append(book.model_dump(mode="json"))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_json("books.json", records)
    save_json("errors.json", errors)

    if records:
        print(json.dumps(records[0], indent=2, ensure_ascii=False))
    print(f"detail_pages={len(books)}, valid={len(records)}, errors={len(errors)}")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, OSError) as error:
        raise SystemExit(f"Scraper failed - {error}") from error
