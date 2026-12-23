# Polite scraper

Collects 60 books from Books to Scrape and saves them as checked JSON.

Built with Python, Requests, Beautiful Soup and Pydantic.

## Run it

You need [uv](https://docs.astral.sh/uv/) and Git.

```bash
git clone https://github.com/minalinsky098/polite-scraper.git
cd polite-scraper
uv run src/main.py
```

`uv run` installs the libraries. The first run takes about 2 minutes because it waits between requests. Later runs read the saved pages in `cache/`.

The results go in `output/`:

- `books.json`: the 60 valid records
- `errors.json`: records that failed validation, with the reasons
- `run-report.json`: counts, duration and failed pages

To see it survive a broken page, run `uv run src/main.py --test-broken-page`.

## Target classification

- **Site:** <https://books.toscrape.com/>
- **Why it is allowed:** toscrape.com describes it as a sandbox for practising web scraping.
- **Scope:** the first 3 catalogue pages and the 60 books they link to.
- **Data collected:** title, price, availability, rating, description and page URL. No personal data.
- **robots.txt:** no robots file found (404). A missing file is not permission, so I rely on the sandbox statement.

I will not reuse this code on another site without checking its rules and terms first.

## Record schema

| Field | Type | Rule |
| --- | --- | --- |
| `title` | string | not empty |
| `product_url` | string | starts with `https://`, unique |
| `price_text` | string | price as shown on the page |
| `price_gbp` | number | greater than 0 |
| `availability_text` | string | required |
| `rating_text` | string | One to Five |
| `description` | string or null | optional |
| `source_page` | string | starts with `https://` |
| `fetched_at` | datetime | when the page was downloaded, in UTC |

## Politeness rules

- The user agent names this project and links to this repo.
- It waits at least 0.5 seconds before every request.
- Requests time out after 10 seconds.
- Timeouts and 5xx errors get one retry. A 403 or 404 gets none.
- Downloaded pages are cached, so they are not requested again.

## Example run

This report is from a run that used the cache:

```json
{
  "started_at": "2026-12-23T11:11:30Z",
  "duration_seconds": 0.8,
  "pages_fetched": 0,
  "cache_hits": 63,
  "valid_records": 60,
  "invalid_records": 0,
  "failed_pages": 0,
  "failures": []
}
```

No browser was needed because the data is already in the HTML the server sends, so a browser would only add cost.

## Limitation

The cache never expires. To pick up new prices, delete `cache/` and run it again.

## Ethics

If a site offers an official API, I would use it, since it is much easier and has better documentation and metadata for the data I need.

If a page is behind a login or paywall, or the site blocks me, I would not try to get around it. I would check if there is an API or look for other sources.

I would only collect the data I need, not everything on the site.
