"""Playwright-based site crawler for extracting content and emails."""

import asyncio
import logging
import re

import typer
from playwright.async_api import TimeoutError as PwTimeout
from playwright.async_api import async_playwright
from sqlalchemy import select

from autolanding.config.paths import results_dir_for
from autolanding.db.models import Business, BusinessStatus, CrawlResult
from autolanding.db.session import get_session

logger = logging.getLogger(__name__)
app = typer.Typer()

SEMAPHORE_LIMIT = 5
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
NAVIGATE_TIMEOUT = 15_000


def _strip_html(html: str) -> str:
    """Extract visible text from HTML by stripping tags."""
    text = re.sub(r"<script[^>]*>[\s\S]*?</script>", "", html, flags=re.IGNORECASE)
    text = re.sub(r"<style[^>]*>[\s\S]*?</style>", "", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _extract_emails(html: str, visible_text: str) -> list[str]:
    """Extract unique emails from both HTML and visible text."""
    combined = html + " " + visible_text
    emails = list(dict.fromkeys(EMAIL_RE.findall(combined)))
    # Filter obvious false positives
    return [e for e in emails if not e.endswith((".png", ".jpg", ".gif", ".svg", ".webp"))]


async def _crawl_one(
    semaphore: asyncio.Semaphore,
    browser,
    business_id: int,
    place_id: str,
    name: str,
    url: str,
) -> None:
    async with semaphore:
        page = await browser.new_page()
        try:
            logger.info("Crawling %s (%s)", url, name)
            await page.goto(url, timeout=NAVIGATE_TIMEOUT, wait_until="networkidle")

            html = await page.content()
            visible_text = _strip_html(html)

            out_dir = results_dir_for(name)
            out_dir.mkdir(parents=True, exist_ok=True)
            screenshot_path = out_dir / "current.png"
            await page.screenshot(path=str(screenshot_path), full_page=True)

            # Extract emails from rendered content and mailto: hrefs
            mailto_emails = await page.eval_on_selector_all(
                'a[href^="mailto:"]',
                "els => els.map(e => e.href.replace('mailto:', '').split('?')[0])",
            )
            html_emails = _extract_emails(html, visible_text)
            all_emails = list(dict.fromkeys(mailto_emails + html_emails))

            with get_session() as session:
                biz = session.get(Business, business_id)
                if not biz:
                    return

                existing_crawl = session.execute(
                    select(CrawlResult).where(CrawlResult.business_id == business_id)
                ).scalar_one_or_none()
                if existing_crawl:
                    existing_crawl.raw_html = html
                    existing_crawl.visible_text = visible_text
                    existing_crawl.screenshot_path = str(screenshot_path)
                    existing_crawl.emails_found = all_emails
                    existing_crawl.error = None
                else:
                    session.add(
                        CrawlResult(
                            business_id=business_id,
                            raw_html=html,
                            visible_text=visible_text,
                            screenshot_path=str(screenshot_path),
                            emails_found=all_emails,
                        )
                    )

                if all_emails and not biz.email:
                    biz.email = all_emails[0]
                biz.status = BusinessStatus.crawled

            logger.info("  OK — %d emails found, screenshot saved", len(all_emails))

        except (PwTimeout, Exception) as exc:
            error_msg = f"{type(exc).__name__}: {exc}"
            logger.warning("  Error crawling %s: %s", url, error_msg)
            with get_session() as session:
                biz = session.get(Business, business_id)
                if not biz:
                    return
                existing_crawl = session.execute(
                    select(CrawlResult).where(CrawlResult.business_id == business_id)
                ).scalar_one_or_none()
                if existing_crawl:
                    existing_crawl.error = error_msg
                else:
                    session.add(
                        CrawlResult(
                            business_id=business_id,
                            raw_html="",
                            visible_text="",
                            error=error_msg,
                        )
                    )
        finally:
            await page.close()


async def _run_crawl(businesses: list[tuple[int, str, str, str]]) -> None:
    semaphore = asyncio.Semaphore(SEMAPHORE_LIMIT)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        tasks = [
            _crawl_one(semaphore, browser, bid, pid, name, url)
            for bid, pid, name, url in businesses
        ]
        await asyncio.gather(*tasks)
        await browser.close()


def _get_businesses_to_crawl(limit: int | None = None) -> list[tuple[int, str, str, str]]:
    with get_session() as session:
        q = (
            select(Business.id, Business.place_id, Business.name, Business.website_url)
            .where(Business.has_website.is_(True))
            .where(Business.status == BusinessStatus.new)
        )
        if limit:
            q = q.limit(limit)
        rows = session.execute(q).all()
    return [(r[0], r[1], r[2], r[3]) for r in rows]


def _get_business_by_id(business_id: int) -> list[tuple[int, str, str, str]]:
    with get_session() as session:
        biz = session.get(Business, business_id)
        if not biz or not biz.website_url:
            return []
        return [(biz.id, biz.place_id, biz.name, biz.website_url)]


@app.command()
def run(
    crawl: bool = typer.Option(False, "--run", help="Crawl all pending businesses"),
    limit: int | None = typer.Option(None, "--limit", help="Max businesses to crawl"),
    business_id: int | None = typer.Option(None, "--business-id", help="Crawl single business"),
) -> None:
    """Site crawler CLI."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    if business_id:
        businesses = _get_business_by_id(business_id)
    elif crawl:
        businesses = _get_businesses_to_crawl(limit)
    else:
        typer.echo("Specify --run [--limit N] or --business-id ID")
        raise typer.Exit(1)

    if not businesses:
        logger.info("No businesses to crawl")
        return

    logger.info("Crawling %d businesses", len(businesses))
    asyncio.run(_run_crawl(businesses))
    logger.info("Done")


if __name__ == "__main__":
    app()
