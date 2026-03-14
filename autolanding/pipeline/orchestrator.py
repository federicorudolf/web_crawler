"""Pipeline orchestrator — chains all stages together with a typer CLI."""

import logging
from enum import Enum

import typer
from rich.console import Console
from rich.table import Table
from sqlalchemy import func, select

from autolanding.db.models import Business
from autolanding.db.session import get_session

logger = logging.getLogger(__name__)
app = typer.Typer()
console = Console()


class PipelineStep(str, Enum):
    search = "search"
    scrape = "scrape"
    crawl = "crawl"
    analyze = "analyze"
    generate = "generate"
    outreach = "outreach"


STEP_ORDER = list(PipelineStep)


def _step_search() -> None:
    from autolanding.agents.search_term_agent import generate as gen_terms

    logger.info("=== Step 1: Generating search terms ===")
    gen_terms()


def _step_scrape() -> None:
    from autolanding.scrapers.google_places import run_all

    logger.info("=== Step 2: Scraping Google Places ===")
    run_all()


def _step_crawl() -> None:
    import asyncio

    from autolanding.crawlers.site_crawler import _get_businesses_to_crawl, _run_crawl

    logger.info("=== Step 3: Crawling websites ===")
    businesses = _get_businesses_to_crawl()
    if businesses:
        asyncio.run(_run_crawl(businesses))
    else:
        logger.info("No businesses to crawl")


def _step_analyze() -> None:
    from autolanding.agents.ux_agent import run_batch

    logger.info("=== Step 4-5: UX analysis + v0 prompt ===")
    run_batch()


def _step_generate() -> None:
    from autolanding.generators.landing_gen import run_batch

    logger.info("=== Step 6: Generating landing pages ===")
    run_batch()


def _step_outreach() -> None:
    from autolanding.outreach.email import run_batch

    logger.info("=== Step 7: Sending outreach emails ===")
    run_batch()


STEP_FUNCTIONS = {
    PipelineStep.search: _step_search,
    PipelineStep.scrape: _step_scrape,
    PipelineStep.crawl: _step_crawl,
    PipelineStep.analyze: _step_analyze,
    PipelineStep.generate: _step_generate,
    PipelineStep.outreach: _step_outreach,
}


def show_status() -> None:
    """Print business counts per status."""
    with get_session() as session:
        rows = session.execute(
            select(Business.status, func.count()).group_by(Business.status)
        ).all()

    table = Table(title="Pipeline Status")
    table.add_column("Status", style="cyan")
    table.add_column("Count", justify="right", style="green")

    total = 0
    for status_val, count in sorted(rows, key=lambda r: r[0].value):
        table.add_row(status_val.value, str(count))
        total += count

    table.add_section()
    table.add_row("TOTAL", str(total), style="bold")
    console.print(table)


def run_from(start_step: PipelineStep) -> None:
    """Run the pipeline from a given step onward."""
    start_idx = STEP_ORDER.index(start_step)
    steps_to_run = STEP_ORDER[start_idx:]
    logger.info("Running pipeline from '%s' (%d steps)", start_step.value, len(steps_to_run))
    for step in steps_to_run:
        try:
            STEP_FUNCTIONS[step]()
        except Exception:
            logger.exception("Pipeline failed at step '%s'", step.value)
            raise


@app.command()
def main(
    status: bool = typer.Option(False, "--status", help="Show business counts per status"),
    run_all: bool = typer.Option(False, "--run-all", help="Run the full pipeline"),
    from_step: PipelineStep | None = typer.Option(
        None, "--from", help="Resume pipeline from this step"
    ),
) -> None:
    """AutoLanding pipeline orchestrator."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    if status:
        show_status()
    elif run_all:
        run_from(PipelineStep.search)
    elif from_step:
        run_from(from_step)
    else:
        typer.echo("Specify --status, --run-all, or --from STEP")
        typer.echo(f"  Steps: {', '.join(s.value for s in PipelineStep)}")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
