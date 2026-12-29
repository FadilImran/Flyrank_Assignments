# The polite scraper

## Target classification

[Books to Scrape](https://books.toscrape.com/) explicitly welcomes scraping practice. I'll visit only the first three catalogue pages and their 60 book pages to collect public book details such as titles, prices, ratings and availability.

[robots.txt](https://books.toscrape.com/robots.txt) returned HTTP 404 (Not Found) in my browser, so I recorded the result as “no robots file found”. The site explicitly invites scraping practice.

I will not reuse this code on another site without checking its rules and terms first.

## Stage 1 — Fetch and cache HTML

I use Python 3.10+ and Requests. From the Assignment 5 folder in Git Bash on Windows, I run these commands to set up the scraper.

```bash
cd scraper
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python src/main.py
```

I check for `cache/catalogue-page-1.html` before contacting the site. If the file is missing, I request the first catalogue page with my GitHub repository in the User-Agent and a 10-second timeout. I only save the HTML if the server returns HTTP 200.

I ran `python src/main.py` twice and got the following results.

```text
FETCH - 50469 bytes
CACHE HIT - 50469 bytes
```

The saved page is included in the repository, so a fresh clone starts with a cache hit.
