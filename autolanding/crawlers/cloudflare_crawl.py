"""Cloudflare Crawl client for assessing existing business websites."""

from autolanding.config.settings import settings


class CloudflareCrawler:
    """Crawls a business URL via Cloudflare's crawl API and returns a
    quality score (0-100) plus extracted page content.
    """

    def __init__(self) -> None:
        self.api_token = settings.cloudflare_api_token

    def crawl(self, url: str) -> dict:
        raise NotImplementedError("Phase 3")

    def score_website(self, crawl_result: dict) -> int:
        raise NotImplementedError("Phase 3")
