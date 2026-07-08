"""
settings.py

Central Scrapy configuration. The settings here are grouped into three
concerns: being a well-behaved scraper (robots.txt, throttling, retries),
rendering JavaScript-heavy pages via Playwright, and wiring up the
custom middlewares/pipelines defined elsewhere in this project.
"""

BOT_NAME = "whisky_scraper"

SPIDER_MODULES = ["whisky_scraper.spiders"]
NEWSPIDER_MODULE = "whisky_scraper.spiders"

# ---------------------------------------------------------------------
# Ethical scraping / good citizenship settings
# ---------------------------------------------------------------------
# Respect the target site's robots.txt rules. Turning this off is
# possible but not recommended - always check a site's terms of
# service and robots.txt before scraping it in anything beyond a
# local learning/testing context.
ROBOTSTXT_OBEY = True

# AutoThrottle adjusts delay between requests automatically based on
# how the server is responding, instead of hammering it at a fixed rate.
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1.0
AUTOTHROTTLE_MAX_DELAY = 20.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
AUTOTHROTTLE_DEBUG = False

# Baseline delay/concurrency, even before AutoThrottle kicks in.
DOWNLOAD_DELAY = 1.0
CONCURRENT_REQUESTS_PER_DOMAIN = 4
CONCURRENT_REQUESTS = 8

# Retry failed requests - including common rate-limit / server-busy codes.
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [429, 500, 502, 503, 504, 408, 403]

DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-GB,en;q=0.9",
}

# ---------------------------------------------------------------------
# Anti-bot middlewares
# ---------------------------------------------------------------------
DOWNLOADER_MIDDLEWARES = {
    # Disable Scrapy's default static User-Agent middleware...
    "scrapy.downloadermiddlewares.useragent.UserAgentMiddleware": None,
    # ...and use our rotating one instead.
    "whisky_scraper.middlewares.RotateUserAgentMiddleware": 400,
    "whisky_scraper.middlewares.TooManyRequestsRetryMiddleware": 543,
}

# ---------------------------------------------------------------------
# Item pipelines (executed in ascending priority order)
# ---------------------------------------------------------------------
ITEM_PIPELINES = {
    "whisky_scraper.pipelines.ValidationPipeline": 100,
    "whisky_scraper.pipelines.DeduplicationPipeline": 200,
    "whisky_scraper.pipelines.TimestampPipeline": 300,
    "whisky_scraper.pipelines.CsvExportPipeline": 400,
}

CSV_OUTPUT_PATH = "data/output/products.csv"

# ---------------------------------------------------------------------
# Playwright configuration (for JavaScript-rendered pages)
# ---------------------------------------------------------------------
# Scrapy needs the asyncio-based Twisted reactor to run Playwright.
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_LAUNCH_OPTIONS = {
    "headless": True,
}
# Give slow-rendering pages a reasonable ceiling before timing out.
PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT = 30000  # milliseconds

# ---------------------------------------------------------------------
# Misc
# ---------------------------------------------------------------------
REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TELNETCONSOLE_ENABLED = False
LOG_LEVEL = "INFO"
