import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START_URL = "https://books.toscrape.com/catalogue/page-1.html"
USER_AGENT = "FlyRankInternship-A9/1.0 (+https://github.com/minalinsky098/polite-scraper)"
TIMEOUT_SECONDS = 10
DELAY_SECONDS = 0.5
MAX_PAGES = 3
CACHE_DIR = Path("cache")


def fetch(url, cache_name):
    cache_file = CACHE_DIR / cache_name

    if cache_file.exists():
        html = cache_file.read_text(encoding="utf-8")
        print(f"CACHE HIT {url} ({len(html)} characters)")
        return html

    time.sleep(DELAY_SECONDS)
    response = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=TIMEOUT_SECONDS,
    )
    if response.status_code != 200:
        raise RuntimeError(f"{url} returned status {response.status_code}")

    response.encoding = "utf-8"
    html = response.text
    CACHE_DIR.mkdir(exist_ok=True)
    cache_file.write_text(html, encoding="utf-8")
    print(f"FETCH {url} ({len(html)} characters)")
    return html


def discover_books():
    page_url = START_URL
    discovered = 0
    source_pages = {}

    for page_number in range(1, MAX_PAGES + 1):
        html = fetch(page_url, f"catalogue-page-{page_number}.html")
        soup = BeautifulSoup(html, "html.parser")

        for link in soup.select("article.product_pod h3 a"):
            book_url = urljoin(page_url, link["href"])
            discovered += 1
            source_pages.setdefault(book_url, page_url)

        next_link = soup.select_one("li.next a")
        if next_link is None:
            break
        page_url = urljoin(page_url, next_link["href"])

    print(
        f"catalogue_pages={page_number}, discovered={discovered}, "
        f"unique_urls={len(source_pages)}"
    )
    return source_pages

def extract_book(book_url, source_page):
    cache_name = book_url.split("/")[-2] + ".html"
    html = fetch(book_url, cache_name)
    fetched_at = datetime.fromtimestamp(
        (CACHE_DIR / cache_name).stat().st_mtime, tz=timezone.utc
    )

    soup = BeautifulSoup(html, "html.parser")
    product = soup.select_one("div.product_main")
    description = soup.select_one("#product_description + p")

    return {
        "title": product.select_one("h1").get_text(strip=True),
        "product_url": book_url,
        "price_text": product.select_one("p.price_color").get_text(strip=True),
        "availability_text": product.select_one("p.availability").get_text(strip=True),
        "rating_text": product.select_one("p.star-rating")["class"][1],
        "description": description.get_text(strip=True) if description else None,
        "source_page": source_page,
        "fetched_at": fetched_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main():
    source_pages = discover_books()

    raw_books = []
    for book_url, source_page in source_pages.items():
        raw_books.append(extract_book(book_url, source_page))

    print(json.dumps(raw_books[0], indent=2, ensure_ascii=False))
    print(f"detail_pages={len(raw_books)}")


if __name__ == "__main__":
    main()