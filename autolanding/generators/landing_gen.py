"""Landing page generator — v0 API with Claude fallback."""

import asyncio
import logging
from pathlib import Path

import httpx
import typer
from anthropic import Anthropic
from playwright.async_api import async_playwright
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from autolanding.config.paths import results_dir_for
from autolanding.config.settings import settings
from autolanding.db.models import Business, BusinessStatus, LandingPage, UxAnalysis
from autolanding.db.session import get_session

logger = logging.getLogger(__name__)
app = typer.Typer()

V0_API_URL = "https://api.v0.dev/v1/generate"

CLAUDE_FALLBACK_SYSTEM = """\
You are an expert frontend developer. Generate a complete, single-file HTML page
using Tailwind CSS (via CDN). Return ONLY the raw HTML, no markdown fences,
no explanation. The page must be mobile-first, modern, and conversion-focused.
"""


def _generate_via_v0(prompt: str) -> str | None:
    """Try generating HTML via the v0 API. Returns HTML or None on failure."""
    if not settings.v0_api_key:
        logger.info("No V0_API_KEY set, skipping v0")
        return None

    try:
        resp = httpx.post(
            V0_API_URL,
            json={"prompt": prompt},
            headers={"Authorization": f"Bearer {settings.v0_api_key}"},
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("html") or data.get("code") or None
    except Exception:
        logger.exception("v0 API call failed, falling back to Claude")
        return None


def _generate_via_claude(prompt: str) -> str:
    """Generate landing HTML via Claude as a fallback."""
    client = Anthropic(api_key=settings.anthropic_api_key)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8192,
        system=CLAUDE_FALLBACK_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    html = response.content[0].text.strip()
    if html.startswith("```"):
        html = html.split("\n", 1)[1]
        html = html.rsplit("```", 1)[0]
    return html


def _save_html(place_id: str, html: str) -> str:
    """Write HTML to deploy path and return the file path."""
    deploy_dir = Path(settings.server_deploy_path) / place_id
    deploy_dir.mkdir(parents=True, exist_ok=True)
    file_path = deploy_dir / "index.html"
    file_path.write_text(html, encoding="utf-8")
    return str(file_path)


async def _screenshot_html(business_name: str, html_path: str) -> None:
    """Screenshot the generated page using Playwright."""
    out_dir = results_dir_for(business_name)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "proposal.png"
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 800})
        await page.goto(f"file://{html_path}", wait_until="networkidle")
        await page.screenshot(path=str(out), full_page=True)
        await browser.close()
    logger.info("  Screenshot saved: %s", out)


def generate_for_business(business_id: int) -> None:
    """Generate a landing page for a single business."""
    with get_session() as session:
        biz = session.execute(
            select(Business)
            .options(joinedload(Business.ux_analysis))
            .where(Business.id == business_id)
        ).scalar_one_or_none()

        if not biz or not biz.ux_analysis:
            logger.warning("Business %d not found or not analyzed", business_id)
            return

        if biz.status != BusinessStatus.analyzed:
            logger.info("Business %d status is %s, skipping", business_id, biz.status.value)
            return

        prompt = biz.ux_analysis.v0_prompt
        logger.info("Generating landing for: %s (id=%d)", biz.name, biz.id)

        html = _generate_via_v0(prompt)
        if not html:
            html = _generate_via_claude(prompt)

        deploy_path = _save_html(biz.place_id, html)
        deploy_url = f"{settings.base_demo_domain}/{biz.place_id}"

        existing = session.execute(
            select(LandingPage).where(LandingPage.business_id == business_id)
        ).scalar_one_or_none()

        if existing:
            existing.raw_html = html
            existing.deploy_path = deploy_path
            existing.deploy_url = deploy_url
        else:
            session.add(
                LandingPage(
                    business_id=business_id,
                    raw_html=html,
                    deploy_path=deploy_path,
                    deploy_url=deploy_url,
                )
            )

        biz.status = BusinessStatus.generated
        biz_name = biz.name
        logger.info("  Landing page stored, deploy_url=%s", deploy_url)

    asyncio.run(_screenshot_html(biz_name, deploy_path))


def run_batch(limit: int | None = None) -> None:
    """Generate landing pages for all analyzed businesses."""
    with get_session() as session:
        q = (
            select(Business.id)
            .join(UxAnalysis)
            .where(Business.status == BusinessStatus.analyzed)
        )
        if limit:
            q = q.limit(limit)
        ids = [row[0] for row in session.execute(q).all()]

    if not ids:
        logger.info("No analyzed businesses to generate landings for")
        return

    logger.info("Generating landing pages for %d businesses", len(ids))
    for bid in ids:
        try:
            generate_for_business(bid)
        except Exception:
            logger.exception("Error generating landing for business %d", bid)
    logger.info("Done")


@app.command()
def run(
    generate: bool = typer.Option(False, "--run", help="Generate for all analyzed businesses"),
    limit: int | None = typer.Option(None, "--limit", help="Max landings to generate"),
    business_id: int | None = typer.Option(None, "--business-id", help="Generate for one business"),
) -> None:
    """Landing generator CLI."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    if business_id:
        generate_for_business(business_id)
    elif generate:
        run_batch(limit)
    else:
        typer.echo("Specify --run [--limit N] or --business-id ID")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
