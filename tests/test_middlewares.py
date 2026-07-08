import unittest
from unittest.mock import MagicMock

from scrapy.http import Request, Response

from whisky_scraper.middlewares import (
    RotateUserAgentMiddleware,
    TooManyRequestsRetryMiddleware,
    USER_AGENTS,
)


class TestRotateUserAgentMiddleware(unittest.TestCase):

    def setUp(self):
        self.middleware = RotateUserAgentMiddleware()

    def test_sets_a_user_agent_header(self):
        request = Request(url="https://example.com")
        self.middleware.process_request(request, spider=None)
        self.assertIn(b"User-Agent", request.headers)

    def test_user_agent_is_from_the_known_pool(self):
        request = Request(url="https://example.com")
        self.middleware.process_request(request, spider=None)
        ua = request.headers["User-Agent"].decode()
        self.assertIn(ua, USER_AGENTS)

    def test_rotates_across_many_requests(self):
        # Not guaranteed to hit every UA, but with enough requests we
        # should see more than one distinct User-Agent chosen overall.
        seen = set()
        for _ in range(50):
            request = Request(url="https://example.com")
            self.middleware.process_request(request, spider=None)
            seen.add(request.headers["User-Agent"].decode())
        self.assertGreater(len(seen), 1)

    def test_custom_user_agent_list_is_respected(self):
        custom_list = ["TestAgent/1.0"]
        middleware = RotateUserAgentMiddleware(user_agents=custom_list)
        request = Request(url="https://example.com")
        middleware.process_request(request, spider=None)
        self.assertEqual(request.headers["User-Agent"].decode(), "TestAgent/1.0")


class TestTooManyRequestsRetryMiddleware(unittest.TestCase):

    def setUp(self):
        self.middleware = TooManyRequestsRetryMiddleware()

    def test_passes_through_normal_response_unchanged(self):
        request = Request(url="https://example.com")
        response = Response(url="https://example.com", status=200, request=request)
        result = self.middleware.process_response(request, response, spider=MagicMock())
        self.assertIs(result, response)

    def test_logs_warning_on_429_with_retry_after(self):
        request = Request(url="https://example.com")
        response = Response(
            url="https://example.com",
            status=429,
            headers={"Retry-After": "30"},
            request=request,
        )
        with self.assertLogs("whisky_scraper.middlewares", level="WARNING") as log:
            self.middleware.process_response(request, response, spider=MagicMock())
        self.assertTrue(any("429" in msg or "Rate limited" in msg for msg in log.output))

    def test_logs_warning_on_429_without_retry_after(self):
        request = Request(url="https://example.com")
        response = Response(url="https://example.com", status=429, request=request)
        with self.assertLogs("whisky_scraper.middlewares", level="WARNING") as log:
            self.middleware.process_response(request, response, spider=MagicMock())
        self.assertTrue(len(log.output) >= 1)

    def test_process_request_returns_none(self):
        request = Request(url="https://example.com")
        result = self.middleware.process_request(request, spider=None)
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
