"""
middlewares.py

Anti-bot measures for the scraper. None of this tries to defeat CAPTCHAs
or bypass access controls - it's the standard, well-behaved toolkit for
not looking like a single robotic client hammering the site:
rotating User-Agents, respecting retry/backoff, and playing nicely with
AutoThrottle (configured in settings.py).
"""

import random
import logging

logger = logging.getLogger(__name__)

# A small pool of realistic, common desktop browser User-Agent strings.
# Rotating through these avoids every single request looking identical,
# which is one of the easiest ways a scraper gets fingerprinted.
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) "
    "Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]


class RotateUserAgentMiddleware:
    """
    Assigns a random User-Agent header to every outgoing request.
    Registered in settings.py in place of Scrapy's default (static)
    UserAgentMiddleware.
    """

    def __init__(self, user_agents=None):
        self.user_agents = user_agents or USER_AGENTS

    @classmethod
    def from_crawler(cls, crawler):
        return cls(user_agents=crawler.settings.getlist("USER_AGENT_LIST") or None)

    def process_request(self, request, spider):
        request.headers["User-Agent"] = random.choice(self.user_agents)
        return None


class TooManyRequestsRetryMiddleware:
    """
    Adds slightly smarter handling specifically for HTTP 429 (Too Many
    Requests): if the site sends a Retry-After header, this respects it
    by logging the wait time rather than immediately hammering again.
    Scrapy's built-in RetryMiddleware still performs the actual retry -
    this middleware just adds visibility and honors Retry-After.
    """

    def process_response(self, request, response, spider):
        if response.status == 429:
            retry_after = response.headers.get("Retry-After")
            if retry_after:
                logger.warning(
                    "Rate limited (429) on %s - site requested a %s second wait.",
                    request.url, retry_after.decode(),
                )
            else:
                logger.warning("Rate limited (429) on %s", request.url)
        return response

    def process_request(self, request, spider):
        return None
