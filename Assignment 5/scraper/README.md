# The polite scraper

## Target classification

[Books to Scrape](https://books.toscrape.com/) explicitly welcomes scraping practice. I'll visit only the first three catalogue pages and their 60 book pages to collect public book details such as titles, prices, ratings and availability.

[robots.txt](https://books.toscrape.com/robots.txt) returned HTTP 404 (Not Found) in my browser, so I recorded the result as “no robots file found”. The site explicitly invites scraping practice.

I will not reuse this code on another site without checking its rules and terms first.

## Run the scraper

I use Python 3.10+ with Requests for downloads, Beautiful Soup for HTML parsing and Pydantic for validation. From the repository root in Git Bash on Windows, I set up the environment once.

```bash
cd "Assignment 5/scraper"
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

From the scraper folder with the environment active, I run:

```bash
python src/main.py
```

I expect 60 unique books in [output/books.json](output/books.json). I replace the output files on each run and use the full product URL to avoid duplicates. I log rejected records and failed pages with their reasons in [output/errors.json](output/errors.json).

## How I collect the pages

I follow the Next link twice and resolve each book link against its catalogue page. I use `FadilImran-FlyRank-A9/1.0 (+https://github.com/FadilImran/Flyrank_Assignments)` as my User-Agent. I wait 0.5 seconds before each network request and set a 10-second timeout. I retry a timeout or 5xx response once and skip 403 and 404 responses immediately.

I cache HTTP 200 responses in `cache/` locally. My first run downloads three catalogue pages and 60 detail pages. Later runs reuse those files without a delay. I use the saved file's modification time for the fetch timestamp.

I didn't need a browser because the server sends the book details in the HTML. One limitation is that my cache never expires, so I could miss a price change until I refresh the saved page.

## Book schema

| Field | Type | Example or meaning |
| --- | --- | --- |
| title | string | Full title |
| product_url | URL | Unique book address |
| price_text | string | £51.77 |
| price_gbp | number | 51.77 |
| availability_text | string | In stock (22 available) |
| rating_text | string | Three |
| description | optional string | null if missing |
| source_page | URL | First catalogue page where I found the book |
| fetched_at | UTC timestamp | Time I saved the detail page |

## Run evidence

I ran the scraper with all 63 pages cached. Here is my [run report](output/run-report.json).

```json
{
  "started_at": "2026-12-30T10:14:15Z",
  "pages_fetched": 0,
  "cache_hits": 63,
  "valid_records": 60,
  "invalid_records": 0,
  "failed_pages": 0,
  "duration_seconds": 0.49
}
```

To test a missing book, I run `python src/main.py --test-failure`. I simulate a 404 locally alongside the real books. I expect 60 valid records and one failed page. I run the normal command again to refresh the output.

## Ethics

I use an official API when one is available. I respect logins, paywalls and blocks and never try to bypass them. I collect only the fields I need for the task.
