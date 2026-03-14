"""UX Analyst Agent — analyzes crawled sites and generates v0 prompts via Claude."""

import json
import logging

import typer
from anthropic import Anthropic
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from autolanding.config.paths import results_dir_for
from autolanding.config.settings import settings
from autolanding.db.models import Business, BusinessStatus, CrawlResult, UxAnalysis
from autolanding.db.session import get_session

logger = logging.getLogger(__name__)
app = typer.Typer()

SYSTEM_PROMPT = """\
You are a senior UX designer specialized in conversion-focused
landing pages for small and medium Argentine businesses.
You will receive the scraped content of a business website.
Your job is to analyze it and return a JSON object with:
{
  "issues": ["list of specific UX/conversion problems found"],
  "recommendations": ["list of concrete improvements"],
  "v0_prompt": "a detailed prompt in English to generate an improved \
single-page landing with Tailwind CSS via v0.dev, incorporating \
the business info and your recommendations. The page must include: \
hero section, services, contact info, WhatsApp CTA button using \
wa.me/{phone}. Mobile-first. Single HTML file, Tailwind CDN.",
  "report_md": "A persuasive markdown document (in Argentine Spanish) \
that explains each proposed change, why it matters, and how it will \
help the business get more customers. Written as a professional pitch \
to the business owner — warm, direct, and concrete. Use headings, \
bullet points, and bold text for emphasis. Start with a brief summary \
of the current site's strengths, then detail the problems found and \
how the new design solves each one. End with a clear call to action."
}
Return ONLY the JSON object, no markdown, no preamble.
"""

TEXT_TRUNCATE_CHARS = 3000


def _build_user_message(biz: Business, crawl: CrawlResult) -> str:
    visible = crawl.visible_text or ""
    truncated = visible[:TEXT_TRUNCATE_CHARS]
    return (
        f"Business name: {biz.name}\n"
        f"Category: inferred from address/content\n"
        f"Phone: {biz.phone or 'N/A'}\n"
        f"Website URL: {biz.website_url or 'N/A'}\n\n"
        f"Scraped content:\n{truncated}"
    )


def _call_claude(user_message: str) -> dict:
    client = Anthropic(api_key=settings.anthropic_api_key)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        raw = raw.rsplit("```", 1)[0]
    return json.loads(raw)


def analyze_business(business_id: int) -> None:
    """Analyze a single business and store UX analysis."""
    with get_session() as session:
        biz = session.execute(
            select(Business)
            .options(joinedload(Business.crawl_result))
            .where(Business.id == business_id)
        ).scalar_one_or_none()

        if not biz or not biz.crawl_result:
            logger.warning("Business %d not found or not crawled", business_id)
            return

        if biz.status != BusinessStatus.crawled:
            logger.info("Business %d status is %s, skipping", business_id, biz.status.value)
            return

        logger.info("Analyzing: %s (id=%d)", biz.name, biz.id)
        user_msg = _build_user_message(biz, biz.crawl_result)

        try:
            result = _call_claude(user_msg)
        except Exception:
            logger.exception("Claude API error for business %d", business_id)
            return

        issues = json.dumps(result.get("issues", []), ensure_ascii=False)
        recommendations = json.dumps(result.get("recommendations", []), ensure_ascii=False)
        v0_prompt = result.get("v0_prompt", "")
        report_md = result.get("report_md", "")

        existing = session.execute(
            select(UxAnalysis).where(UxAnalysis.business_id == business_id)
        ).scalar_one_or_none()

        if existing:
            existing.issues = issues
            existing.recommendations = recommendations
            existing.v0_prompt = v0_prompt
        else:
            session.add(
                UxAnalysis(
                    business_id=business_id,
                    issues=issues,
                    recommendations=recommendations,
                    v0_prompt=v0_prompt,
                )
            )

        biz.status = BusinessStatus.analyzed

        # Write the selling-pitch report to results/<name>/report.md
        if report_md:
            out_dir = results_dir_for(biz.name)
            out_dir.mkdir(parents=True, exist_ok=True)
            report_path = out_dir / "report.md"
            report_path.write_text(report_md, encoding="utf-8")
            logger.info("  Report written to %s", report_path)

        logger.info("  Analysis stored for %s", biz.name)


def run_batch(limit: int | None = None) -> None:
    """Analyze all crawled businesses."""
    with get_session() as session:
        q = (
            select(Business.id)
            .join(CrawlResult)
            .where(Business.status == BusinessStatus.crawled)
        )
        if limit:
            q = q.limit(limit)
        ids = [row[0] for row in session.execute(q).all()]

    if not ids:
        logger.info("No crawled businesses to analyze")
        return

    logger.info("Analyzing %d businesses", len(ids))
    for bid in ids:
        analyze_business(bid)
    logger.info("Done")


@app.command()
def run(
    analyze: bool = typer.Option(False, "--run", help="Analyze all crawled businesses"),
    limit: int | None = typer.Option(None, "--limit", help="Max businesses to analyze"),
    business_id: int | None = typer.Option(None, "--business-id", help="Analyze single business"),
) -> None:
    """UX agent CLI."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    if business_id:
        analyze_business(business_id)
    elif analyze:
        run_batch(limit)
    else:
        typer.echo("Specify --run [--limit N] or --business-id ID")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
