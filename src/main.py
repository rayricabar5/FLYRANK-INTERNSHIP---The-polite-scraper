import requests
from pathlib import Path

# Target Website
URL = "https://books.toscrape.com/"

CACHE_PATH = Path(__file__).parent.parent/"cache"/"catalogue-page-1.html"

HEADERS = {
    "User-agent": "FlyRankInternshipA9/1.0 (+https://github.com/rayricabar5/FLYRANK-INTERNSHIP---The-polite-scraper)"
}

def fetch_catalogue():

    if CACHE_PATH.exists():
        html = CACHE_PATH.read_text(encoding="utf-8")

        print("CACHE HIT")
        print(f"Response size: {len(html.encode('utf-8'))} bytes")

        return html

    print ("FETCH")

    try:
        response = requests.get(
            URL,
            headers = HEADERS,
            timeout = 10
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"Fetch failed: HTTP {response.status_code}"
            )

        #READ HTML RESPONSE
        html = response.text

        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)

        CACHE_PATH.write_text(html, encoding="utf-8")

        size = len(html.encode('utf-8'))

        print(f"Response size: {size} bytes")
        print(f"Saved to: {CACHE_PATH}")

        return html

    except requests.RequestException as error:
        print(f"Request error: {error}")

    except RuntimeError as error:
        print(error)

if __name__ == "__main__":
    fetch_catalogue()