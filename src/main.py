import time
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


def main():
    discover_books()


if __name__ == "__main__":
    main()