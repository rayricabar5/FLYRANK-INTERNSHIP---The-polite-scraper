import requests
import time
import json
import hashlib

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime, timezone
from pydantic import BaseModel, field_validator

# Target Website
START_URL = "https://books.toscrape.com/"

#main cache directory
CACHE_DIR = Path(__file__).parent.parent/"cache"
DETAIL_CACHE_DIR = CACHE_DIR / "detail-pages"
OUTPUT_DIR = Path(__file__).parent.parent/"output"

#output directory
DATA_DIR = Path(__file__).parent.parent/"data"

RUN_STATS = {
    "pages_fetched": 0,
    "cache_hits": 0,
    "failed_pages": 0
}

HEADERS = {
    "User-agent": "FlyRankInternshipA9/1.0 (+https://github.com/rayricabar5/FLYRANK-INTERNSHIP---The-polite-scraper)"
}

REQUEST_DELAY = 0.5

last_request_time = None

class Book(BaseModel):
    title: str
    product_url: str
    price_text: str
    price_gbp: float
    availability_text: str
    rating_text: str
    description: str | None = None
    source_page: str
    fetched_at: str

    @field_validator("product_url", "source_page")
    @classmethod
    def validate_url(cls, value):
        if not value.startswith("https://"):
            raise ValueError("URL must start with https://")
        return value


#USED TO FETCH CATALOGUE PAGES
def fetch_catalogue(page_url, page_number):
    global last_request_time

    cache_path = CACHE_DIR / f"catalogue-page-{page_number}.html"

    if cache_path.exists() and cache_path.stat().st_size>0:
        html = cache_path.read_text(encoding="utf-8")
        
        print(f"CACHE HIT: Page {page_number}")
        print(f"Response size: {len(html.encode('utf-8'))} bytes")

        return html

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

        CACHE_DIR.mkdir(parents=True, exist_ok=True)

        cache_path.write_text(html, encoding='utf-8')


        size = len(html.encode('utf-8'))

        print(f"Response size: {size} bytes")
        # print(f"Saved to: {CACHE_DIR}")

        return html

    except requests.RequestException as error:
        raise RuntimeError(f"Request error: {error}") from error

    except RuntimeError as error:
        print(error)

def fetch_page(page_url, cache_path, label):
    global last_request_time


    if cache_path.exists() and cache_path.stat().st_size>0:
        html = cache_path.read_text(encoding="utf-8")

        RUN_STATS["cache_hits"] += 1

        fetched_at = datetime.fromtimestamp(
            cache_path.stat().st_mtime,
            tz = timezone.utc
        ).isoformat(timespec="seconds").replace("+00:00", "Z")
        
        print(f"Response size: {len(html.encode('utf-8'))} bytes")

        return html, fetched_at

    print (f"FETCH {label}")

    for attempt in range(2):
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

            if 500 <= response.status_code <= 599:
                if attempt == 0:
                    print(f"Server error {response.status_code}. Retrying...")
                    time.sleep(2)
                    continue

                raise RuntimeError(
                    f"Fetch failed after retry: HTTP {response.status_code}"
                )

            response.raise_for_status()

            #READ HTML RESPONSE
            html = response.text

            cache_path.parent.mkdir(parents=True, exist_ok=True)

            cache_path.write_text(html, encoding='utf-8')

            RUN_STATS["pages_fetched"] += 1

            fetched_at = datetime.fromtimestamp(
                cache_path.stat().st_mtime,
                tz=timezone.utc
            ).isoformat(timespec="seconds").replace("+00:00", "Z")

            # size = len(html.encode('utf-8'))

            # print(f"Response size: {size} bytes")
            # print(f"Saved to: {CACHE_DIR}")

            return html, fetched_at

        except requests.Timeout as error:
            if attempt == 0:
                print("REQUEST TIMEOUT. Retrying once")
                time.sleep(2)
                continue

            raise RuntimeError(f"Request timed out after retry: {error}") from error

        except requests.RequestException as error:
            raise RuntimeError(f"Request error: {error}") from error
    
    raise RuntimeError("Request failed after retry")

        
#USED TO DISCOVER CATALOGUE PAGES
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

#USED TO DISCOVER CATALOGUE PAGES
def discover_pages():
    current_url = START_URL

    discovered_books = []
    visited_pages = set()

    catalogue_pages = 0

    while catalogue_pages < 3:
        if current_url in visited_pages:
            break

        visited_pages.add(current_url)
        catalogue_pages += 1

        cache_path = CACHE_DIR/f"catalogue-page-{catalogue_pages}.html"

        html, fetched_at = fetch_page(current_url, cache_path, f"Catalogue page {catalogue_pages}")

        soup = BeautifulSoup(html, "html.parser")

        book_elements = soup.select("article.product_pod h3 a")

        for book in book_elements:
            href = book.get("href")

            if href:
                absolute_url = urljoin(current_url, href)
                discovered_books.append({
                    "product_url": absolute_url, 
                    "source_page": current_url
                    })

        next_element = soup.select_one("li.next a")

        if next_element is None:
            break

        next_href = next_element.get("href")

        current_url = urljoin(current_url, next_href)

    unique_books = list({
        book["product_url"]: book
        for book in reversed(discovered_books)
    }.values())

    print("\n--- CATALOGUE SUMMARY ---")
    print(f"catalogue_pages={catalogue_pages}")
    print(f"discovered={len(discovered_books)}")
    print(f"unique_urls={len(unique_books)}")

    return unique_books

#EXTRACTING BOOK DETAILS

def extract_book_details(book):
    product_url = book["product_url"]
    source_page = book["source_page"]

    filename = hashlib.sha256(
        product_url.encode('utf-8')
    ).hexdigest() + ".html"

    cache_path = DETAIL_CACHE_DIR / filename

    html, fetched_at = fetch_page(
        product_url,
        cache_path,
        "Book Detail"
    )

    soup = BeautifulSoup(html, "html.parser")

    product_main = soup.select_one("div.product_main")

    if product_main is None:
        raise ValueError(f"Product area not found: {product_url}")

    title_element = product_main.select_one("h1")

    title = (
        title_element.get_text(strip=True)
        if title_element else None
    )

    price_element = product_main.select_one("p.price_color")

    price = (
        price_element.get_text(strip=True)
        if price_element else None
    )

    availability_element = product_main.select_one("p.instock.availability")

    availability = (
        availability_element.get_text(strip=True)
        if availability_element else None
    )

    rating_element = product_main.select_one("p.star-rating")

    rating_text = None

    if rating_element:
        rating_classes = rating_element.get("class", [])

        rating_text = next(
            (
                rating
                for rating in rating_classes
                if rating != "star-rating"
            ),
            None
        )

    description_element = soup.select_one(
        "#product_description + p"
    )

    description = (
        description_element.get_text(" ", strip=True)
        if description_element else None
    )

    record = {
        "title": title,
        "product_url": product_url,
        "price_text": price,
        "availability_text": availability,
        "rating_text": rating_text,
        "description": description,
        "source_page": source_page,
        "fetched_at": fetched_at
    }

    return record

def clean_and_validate(raw_records):
    valid_records = []
    invalid_records = []
    seen_urls = set()

    for raw_record in raw_records:
        try:
            price = raw_record["price_text"]

            cleaned_price = (
                price
                .replace("Â£", "")
                .replace("£", "")
                .replace(",", "")
                .strip()
            )

            price_gbp = float(cleaned_price)

            normalized_record = {
                **raw_record,
                "price_gbp": price_gbp
            }

            book = Book.model_validate(normalized_record)

            if book.product_url in seen_urls:
                continue

            seen_urls.add(book.product_url)

            valid_records.append(book.model_dump())

        except Exception as error:
            invalid_records.append({
                "record": raw_record,
                "reason": str(error)
            })

    return valid_records, invalid_records

def save_clean_records(raw_records):
    valid_records, invalid_records = clean_and_validate(raw_records)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    books_path = OUTPUT_DIR / "books.json"
    errors_path = OUTPUT_DIR / "errors.json"

    books_path.write_text(
        json.dumps(valid_records, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    errors_path.write_text(
        json.dumps(invalid_records, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n--- VALIDATION SUMMARY ---")
    print(f"valid_records={len(valid_records)}")
    print(f"invalid_records={len(invalid_records)}")
    print(f"unique_urls={len({book['product_url'] for book in valid_records})}")
    print(f"books_saved={books_path}")
    print(f"errors_saved={errors_path}")

    return valid_records, invalid_records

def save_run_report(start_time, start_clock, valid_records, invalid_records):
    duration = time.monotonic() - start_clock

    report = {
        "start_time": start_time.isoformat(timespec = "seconds").replace("+00:00", "Z"),
        "duration_seconds": round(duration, 2),
        "pages_fetched": RUN_STATS["pages_fetched"],
        "cache_hits": RUN_STATS["cache_hits"],
        "valid_records": len(valid_records),
        "invalid_records": len(invalid_records),
        "failed_pages": RUN_STATS["failed_pages"]
    }

    report_path = OUTPUT_DIR / "run-report.json"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_path.write_text(
        json.dumps(report, indent = 4), encoding = "utf-8"
    )

    print("\n--- RUN REPORT ---")
    print(json.dumps(report, indent=4))

def main():
    RUN_STATS["pages_fetched"] = 0
    RUN_STATS["cache_hits"] = 0
    RUN_STATS["failed_pages"] = 0
    
    start_time = datetime.now(timezone.utc)
    start_clock = time.monotonic()
    failed_pages = []

    books = discover_pages()
    

    books.append({
        "product_url": "https://example.invalid/fake-book/index.html",
        "source_page": START_URL
    })

    raw_records = []

    for index, book in enumerate(books, start=1):
        print(f"\nProcessing book {index}/{len(books)}")

        try:
            record = extract_book_details(book)
            raw_records.append(record)

        except Exception as error:
            RUN_STATS["failed_pages"] += 1

            failed_pages.append({
                "product_url": book["product_url"],
                "reason": str(error)
            })

            print(f"Failed: {book['product_url']}")
            print(f"Reason: {error}")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_path = DATA_DIR/"raw_records.json"

    output_path.write_text(
        json.dumps(raw_records, indent=4, ensure_ascii=False),
        encoding ="utf-8"
    )

    print("\n--- SAMPLE RECORD ---")

    if raw_records:
        print(json.dumps(
            raw_records[0],
            indent=4,
            ensure_ascii=False
        ))

    print("\n---- DETAILS SUMMARY ----")
    print(f"detail_pages={len(raw_records)}")
    print(f"records_saved={output_path}")

    valid_records, invalid_records = save_clean_records(raw_records)

    save_run_report(
        start_time,
        start_clock,
        valid_records,
        invalid_records
    )

if __name__ == "__main__":
    main()