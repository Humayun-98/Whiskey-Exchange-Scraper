# Whisky Exchange Scraper

A production-style web scraping pipeline built with **Scrapy** and **Playwright** to extract
structured product data from an online whisky retailer's catalogue, with built-in handling
for JavaScript-rendered content and common anti-bot considerations.

## Features

- **Dynamic Content Handling** — Uses `scrapy-playwright` to render product pages, so
  client-side injected data (prices, stock status, ratings) is captured correctly instead
  of scraping an incomplete initial HTML response.
- **Anti-Bot Measures** — Rotating User-Agent headers, AutoThrottle-based rate limiting,
  retry logic with backoff for rate-limit/server-busy responses, and strict adherence to
  `robots.txt`.
- **Structured Data Extraction** — A typed `WhiskyProductItem` with an `ItemLoader` that
  cleans and normalizes messy scraped text (prices, ABV, volume units, ratings) into
  consistent typed values.
- **Data Pipeline** — Validation (drops incomplete items), deduplication (drops repeat
  products across category pages), timestamping, and CSV export, each as a separate,
  independently testable pipeline stage.
- **Fully Tested** — Every parsing function, pipeline, and middleware is unit tested using
  hand-built HTML fixtures, so the full suite runs without hitting the live site or needing
  a real browser installed.

## A Note on Responsible Scraping

This project is built as a learning/portfolio exercise in scraping architecture. Before
pointing it at any live website:

- Check that site's **Terms of Service** and `robots.txt` to confirm scraping is permitted.
- Keep `ROBOTSTXT_OBEY = True` (the default in `settings.py`) unless you have explicit
  permission to do otherwise.
- Keep request rates low (`AUTOTHROTTLE` is enabled by default) — the goal is to look like
  a single polite visitor, not to overwhelm the server.
- Never attempt to bypass CAPTCHAs, logins, or other access controls. If a site blocks
  automated access, that's a signal to stop, not a puzzle to solve.

## Project Structure

```
whisky_exchange_scraper/
│
├── README.md
├── requirements.txt
├── .gitignore
├── scrapy.cfg                          # Scrapy project descriptor
├── run_scraper.py                      # Convenience CLI entry point
│
├── whisky_scraper/                     # Scrapy project package
│   ├── __init__.py
│   ├── settings.py                     # Anti-bot, Playwright, and pipeline configuration
│   ├── items.py                        # WhiskyProductItem field definitions
│   ├── loaders.py                      # ItemLoader + text-cleaning processors
│   ├── middlewares.py                  # User-Agent rotation, rate-limit logging
│   ├── pipelines.py                    # Validation, dedup, timestamp, CSV export
│   └── spiders/
│       ├── __init__.py
│       └── whisky_spider.py            # Listing + product page parsing logic
│
├── tests/
│   ├── __init__.py
│   ├── fixtures/                       # Hand-built sample HTML (not from the live site)
│   │   ├── sample_listing_page.html
│   │   ├── sample_listing_page_last.html
│   │   ├── sample_product_page.html
│   │   └── sample_product_page_out_of_stock.html
│   ├── test_items.py
│   ├── test_loaders.py
│   ├── test_middlewares.py
│   ├── test_pipelines.py
│   └── test_spider_parsing.py
│
└── data/
    └── output/                         # Scraped CSV output lands here (gitignored)
```

## Setup

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd whisky_exchange_scraper

# 2. Create a virtual environment
python3 -m venv venv
source venv/bin/activate       # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Playwright's browser binaries (one-time step)
playwright install chromium
```

## Running the Scraper

```bash
# Run with the default start URL and no page limit
python run_scraper.py

# Run against a specific category page
python run_scraper.py --start-url "https://www.thewhiskyexchange.com/c/49/scotch-whisky"

# Limit the crawl to 2 listing pages (good for a quick test run)
python run_scraper.py --max-pages 2
```

Alternatively, use Scrapy's own CLI directly:

```bash
scrapy crawl whisky_spider -a max_pages=2
```

Scraped results are appended to `data/output/products.csv` as they're collected.

### Before running against the live site

The CSS selectors in `whisky_scraper/spiders/whisky_spider.py` (e.g. `.product-card__link`,
`.product-action__price`) are written to match a *typical* e-commerce listing/product page
structure. Real sites update their HTML over time, so inspect the live page in your
browser's developer tools first and adjust the selectors in `parse()` and `parse_product()`
to match the current markup before relying on real output.

## Running Tests

The test suite uses hand-authored HTML fixtures instead of live network calls, so it runs
quickly and deterministically with no internet connection or Playwright browser required:

```bash
# Using unittest
python -m unittest discover tests

# Using pytest
pytest tests/ -v
```

## Data Fields Collected

| Field | Description |
|---|---|
| `name` | Product name |
| `distillery` | Distillery/producer name |
| `price` | Numeric price, cleaned of currency symbols |
| `currency` | Currency symbol detected (£, $, €) |
| `availability` | Normalized to `in_stock`, `out_of_stock`, `pre_order`, or `unknown` |
| `abv` | Alcohol by volume, as a percentage |
| `volume_cl` | Bottle volume, normalized to centilitres |
| `region` | Whisky region (e.g. Speyside, Highland) |
| `whisky_type` | e.g. Single Malt, Blended, Bourbon |
| `rating` | Average customer rating |
| `review_count` | Number of customer reviews |
| `image_url` | Product image URL |
| `product_url` | Canonical product page URL |
| `scraped_at` | UTC timestamp added by the pipeline |

## Possible Future Improvements

- Add proxy rotation support for larger-scale crawls
- Store results in a database (SQLite/PostgreSQL) instead of CSV
- Add a JSON Schema or Pydantic validation layer for stricter data quality checks
- Add integration tests that run Playwright against a local test HTML server
- Add a Scrapy extension to email/alert on crawl completion or failure
