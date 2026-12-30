"""Entry point for the Books to Scrape scraper."""

import time
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup


START_URL = "https://books.toscrape.com/catalogue/page-1.html"
CACHE_DIR = Path(__file__).resolve().parents[1] / "cache"
USER_AGENT = "FadilImran-FlyRank-A9/1.0 (+https://github.com/FadilImran/Flyrank_Assignments)"
MAX_PAGES = 3


def fetch_page(url, page_number):
    cache_file = CACHE_DIR / f"catalogue-page-{page_number}.html"

    if cache_file.is_file():
        html = cache_file.read_bytes()
        print(f"CACHE HIT - page {page_number} - {len(html)} bytes")
        return html

    time.sleep(0.5)
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)

    if response.status_code != 200:
        raise SystemExit(f"Failed to fetch {url} - HTTP {response.status_code}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file.write_bytes(response.content)
    print(f"FETCH - page {page_number} - {len(response.content)} bytes")
    return response.content

def main():
    page_url = START_URL
    book_urls = []
    catalogue_pages = 0

    for page_number in range(1, MAX_PAGES + 1):
        html = fetch_page(page_url, page_number)
        soup = BeautifulSoup(html, "html.parser")
        catalogue_pages += 1

        book_links = soup.select("article.product_pod h3 a[href]")

        for link in book_links:
            book_url = urljoin(page_url, link["href"])
            book_urls.append(book_url)

        if page_number == MAX_PAGES:
            break

        next_link = soup.select_one("li.next a[href]")

        if next_link is None:
            raise SystemExit(f"Missing Next Link on catalogue page {page_number}")

        page_url = urljoin(page_url, next_link["href"])

    unique_urls = list(dict.fromkeys(book_urls))

    print(
        f"catalogue_pages={catalogue_pages}, "
        f"discovered={len(book_urls)}, "
        f"unique_urls={len(unique_urls)}"
    )


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, OSError) as error:
        raise SystemExit(f"Scraper failed - {error}") from error
