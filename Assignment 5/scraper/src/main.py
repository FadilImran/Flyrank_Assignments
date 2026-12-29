"""Entry point for the Books to Scrape scraper."""

from pathlib import Path

import requests


URL = "https://books.toscrape.com/catalogue/page-1.html"
CACHE_FILE = Path(__file__).resolve().parents[1] / "cache" / "catalogue-page-1.html"
USER_AGENT = "FadilImran-FlyRank-A9/1.0 (+https://github.com/FadilImran/Flyrank_Assignments)"


def main():
    if CACHE_FILE.is_file():
        html = CACHE_FILE.read_bytes()
        print(f"CACHE HIT - {len(html)} bytes")
        return

    response = requests.get(URL, headers={"User-Agent": USER_AGENT}, timeout=10)
    if response.status_code != 200:
        raise SystemExit(f"Fetch failed - HTTP {response.status_code}")

    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_bytes(response.content)
    print(f"FETCH - {len(response.content)} bytes")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, OSError) as error:
        raise SystemExit(f"Scraper failed - {error}") from error
