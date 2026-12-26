## Robots.txt Check

- **Target:** https://books.toscrape.com/
- **Scraping Scope:** First 3 cataloguepages only
- **Data to Collect:** Book Title, Book price, Availability Status, Book rating, Product page URL

**Justification:** Collecting publicly displayed book catalogue information from a website explicitly designed for scraping practice is appropriate for learning web scraping techniques within the intended scope of the assignment.

- **Robots URL:** https://books.toscrape.com/robots.txt
- **HTTP Status:** 404 Not Found
- **Result:** no robots file found

The server returned HTTP 404 when requesting the robots.txt file. This indicates that no robots file was found at the requested location. Its absence does not automatically grant permission to scrape other websites.

**Responsible Scraping:** I will not reuse this code on another site without checking its rules and terms first.