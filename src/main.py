import requests
import time

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Target Website
START_URL = "https://books.toscrape.com/"

CACHE_DIR = Path(__file__).parent.parent/"cache"

HEADERS = {
    "User-agent": "FlyRankInternshipA9/1.0 (+https://github.com/rayricabar5/FLYRANK-INTERNSHIP---The-polite-scraper)"
}

REQUEST_DELAY = 0.5

last_request_time = None

def fetch_catalogue(page_url, page_number):
    global last_request_time

    cache_path = CACHE_DIR / f"catalogue-page-{page_number}.html"

    if cache_path.exists() and cache_path.stat().st_size>0:
        html = cache_path.read_text(encoding="utf-8")

        print(f"CACHE HIT: Page {page_number}")
        print(f"Response size: {len(html.encode('utf-8'))} bytes")

        return html

    print ("FETCH")

    if last_request_time is not None:
        elapsed_time = time.monotonic() - last_request_time
        remaining = REQUEST_DELAY - elapsed_time

        if remaining > 0:
            time.sleep(remaining)

    try:
        response = requests.get(
            page_url,
            headers = HEADERS,
            timeout = 10
        )

        last_request_time = time.monotonic()

        if response.status_code != 200:
            raise RuntimeError(
                f"Fetch failed: HTTP {response.status_code}"
            )

        #READ HTML RESPONSE
        html = response.text

        CACHE_DIR.parent.mkdir(parents=True, exist_ok=True)

        cache_path.write_text(html, encoding='utf-8')

        size = len(html.encode('utf-8'))

        print(f"Response size: {size} bytes")
        # print(f"Saved to: {CACHE_DIR}")

        return html

    except requests.RequestException as error:
        print(f"Request error: {error}")

    except RuntimeError as error:
        print(error)

def discover_catalogue():
    current_url = START_URL

    discovered_urls = []
    visited_pages = set()

    catalogue_pages = 0

    while catalogue_pages < 3:
        if current_url in visited_pages:
            break

        visited_pages.add(current_url)
        catalogue_pages += 1

        html = fetch_catalogue(current_url, catalogue_pages)

        soup = BeautifulSoup(html, "html.parser")

        book_elements = soup.select("article.product_pod h3 a")

        for book in book_elements:
            href = book.get("href")

            if href:
                absolute_url = urljoin(current_url, href)
                discovered_urls.append(absolute_url)

        next_element = soup.select_one("li.next a")

        if next_element is None:
            break

        next_href = next_element.get("href")

        current_url = urljoin(current_url, next_href)

    unique_urls = list(dict.fromkeys(discovered_urls))

    print("\n--- CRAWLING SUMMARY ---")
    print(f"catalogue_pages={catalogue_pages}")
    print(f"discovered={len(discovered_urls)}")
    print(f"unique_urls={len(unique_urls)}")

    return unique_urls

if __name__ == "__main__":
    discover_catalogue()