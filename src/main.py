from pathlib import Path

import requests

START_URL = "https://books.toscrape.com/catalogue/page-1.html"
USER_AGENT = "FlyRankInternship-A9/1.0 (+https://github.com/minalinsky098/polite-scraper)"
TIMEOUT_SECONDS = 10
CACHE_DIR = Path("cache")


def fetch(url, cache_name):
    cache_file = CACHE_DIR / cache_name

    if cache_file.exists():
        html = cache_file.read_text(encoding="utf-8")
        print(f"CACHE HIT {url} ({len(html)} characters)")
        return html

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


def main():
    fetch(START_URL, "catalogue-page-1.html")


if __name__ == "__main__":
    main()