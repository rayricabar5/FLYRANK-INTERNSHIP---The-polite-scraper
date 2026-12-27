# The Polite Scraper

A Python-based web scraper developed as part of the FlyRank AI Internship assignment. It collects book catalogue information from [Books to Scrape](https://books.toscrape.com/), validates the extracted records, and stores the results in structured JSON files.

## Target Website and Scraping Scope

- **Target Website:** [Books to Scrape](https://books.toscrape.com/)
- **Scraping Scope:** First three catalogue pages only
- **Data to Collect:**
  - Book title
  - Book price
  - Availability status
  - Book rating
  - Product page URL

**Justification**

Collecting publicly displayed book catalogue information from a website explicitly designed for scraping practice is appropriate for learning web scraping techniques within the intended scope of this assignment.

## Robots.txt Inspection

- **Robots.txt URL:** https://books.toscrape.com/robots.txt
- **HTTP Status:** 404 Not Found
- **Result:** No robots.txt file found

The server returned an HTTP 404 response when requesting the website's `robots.txt` file. This indicates that no robots.txt file was found at the requested location. However, its absence does not automatically grant permission to scrape other websites.

**Responsible Scraping**

I will not reuse this code on another website without first checking its applicable rules and terms of use.

## Sample Run Evidence

The following report was generated from an actual execution of the scraper. It demonstrates successful processing of 60 valid records while handling one intentionally introduced test failure.

```json
{
    "start_time": "2026-12-27T15:11:18Z",
    "duration_seconds": 4.78,
    "pages_fetched": 0,
    "cache_hits": 63,
    "valid_records": 60,
    "invalid_records": 0,
    "failed_pages": 1
}
```

The zero successful network fetches indicate that all 63 legitimate pages were retrieved from the local cache during this run. The single failed page corresponds to the intentionally introduced test URL.

## Why No Browser Was Needed

This assignment did not require browser automation because the information being collected was already present in the HTML returned by the website's server. Using a browser would only introduce additional processing overhead without providing any necessary functionality.

## Limitations

The scraper is specifically designed for Books to Scrape and is limited to its first three catalogue pages. It also relies on the website's existing HTML structure and CSS selectors; therefore, changes to the page layout may require corresponding updates to the extraction logic.

## Ethical Considerations

This project is intended for controlled web scraping practice. When collecting information from websites, I should prioritize official APIs whenever available, never attempt to bypass logins, paywalls, or other access restrictions, and collect only the information necessary for the intended task. All scraping activities should respect the website's rules, terms of use, and reasonable request limits.