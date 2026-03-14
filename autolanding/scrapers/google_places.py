"""Google Places API (New) — textSearch scraper for Argentine businesses."""

import logging
import time
from pathlib import Path

import httpx
import typer
from sqlalchemy import select

from autolanding.config.settings import settings
from autolanding.db.models import Business
from autolanding.db.session import get_session

logger = logging.getLogger(__name__)
app = typer.Typer()

SEARCH_TERMS_PATH = Path(__file__).resolve().parents[2] / "search_terms.md"
API_URL = "https://places.googleapis.com/v1/places:searchText"
FIELD_MASK = (
    "places.id,places.displayName,places.formattedAddress,"
    "places.nationalPhoneNumber,places.websiteUri,places.businessStatus"
)
MAX_RETRIES = 5
BASE_DELAY = 1.0


def _read_unchecked_terms() -> list[str]:
    if not SEARCH_TERMS_PATH.exists():
        return []
    terms = []
    for line in SEARCH_TERMS_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("- [ ]"):
            term = line.strip().removeprefix("- [ ]").strip()
            if term:
                terms.append(term)
    return terms


def _mark_term_done(term: str) -> None:
    content = SEARCH_TERMS_PATH.read_text(encoding="utf-8")
    content = content.replace(f"- [ ] {term}", f"- [x] {term}", 1)
    SEARCH_TERMS_PATH.write_text(content, encoding="utf-8")


def _search_text(client: httpx.Client, query: str) -> list[dict]:
    """Call textSearch API with pagination, returning all place results."""
    all_places: list[dict] = []
    page_token: str | None = None

    while True:
        body: dict = {"textQuery": query, "languageCode": "es"}
        if page_token:
            body["pageToken"] = page_token

        for attempt in range(MAX_RETRIES):
            resp = client.post(
                API_URL,
                json=body,
                headers={
                    "X-Goog-Api-Key": settings.google_places_api_key,
                    "X-Goog-FieldMask": FIELD_MASK,
                },
            )
            if resp.status_code == 429:
                delay = BASE_DELAY * (2**attempt)
                logger.warning("Rate limited, backing off %.1fs", delay)
                time.sleep(delay)
                continue
            resp.raise_for_status()
            break
        else:
            logger.error("Max retries exceeded for query: %s", query)
            break

        data = resp.json()
        places = data.get("places", [])
        all_places.extend(places)

        page_token = data.get("nextPageToken")
        if not page_token:
            break

    return all_places


def _upsert_business(place: dict) -> tuple[bool, str]:
    """Upsert a place into the businesses table. Returns (is_new, place_id)."""
    place_id = place.get("id", "")
    display_name = place.get("displayName", {}).get("text", "Unknown")
    address = place.get("formattedAddress", "")
    phone = place.get("nationalPhoneNumber")
    website = place.get("websiteUri")

    with get_session() as session:
        existing = session.execute(
            select(Business).where(Business.place_id == place_id)
        ).scalar_one_or_none()

        if existing:
            return False, place_id

        biz = Business(
            place_id=place_id,
            name=display_name,
            address=address,
            phone=phone,
            website_url=website,
            has_website=bool(website),
        )
        session.add(biz)
    return True, place_id


def process_term(client: httpx.Client, term: str) -> tuple[int, int]:
    """Process a single search term. Returns (total_found, new_count)."""
    places = _search_text(client, term)
    new_count = 0
    for place in places:
        is_new, _ = _upsert_business(place)
        if is_new:
            new_count += 1
    return len(places), new_count


def run_all() -> None:
    """Process all unchecked terms from search_terms.md."""
    terms = _read_unchecked_terms()
    if not terms:
        logger.info("No unchecked search terms found")
        return

    logger.info("Processing %d unchecked search terms", len(terms))
    total_found = 0
    total_new = 0

    with httpx.Client(timeout=30) as client:
        for i, term in enumerate(terms, 1):
            logger.info("[%d/%d] Searching: %s", i, len(terms), term)
            try:
                found, new = process_term(client, term)
                total_found += found
                total_new += new
                logger.info("  Found %d places (%d new)", found, new)
                _mark_term_done(term)
            except Exception:
                logger.exception("  Error processing term: %s", term)

    logger.info(
        "Done. Total places found: %d, New businesses: %d", total_found, total_new
    )


def run_single(term: str) -> None:
    """Process a single search term."""
    logger.info("Searching: %s", term)
    with httpx.Client(timeout=30) as client:
        found, new = process_term(client, term)
    logger.info("Found %d places (%d new)", found, new)


@app.command()
def run(
    run_all_terms: bool = typer.Option(False, "--run", help="Process all unchecked terms"),
    term: str | None = typer.Option(None, "--term", help="Process a single search term"),
) -> None:
    """Google Places scraper CLI."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    if term:
        run_single(term)
    elif run_all_terms:
        run_all()
    else:
        typer.echo("Specify --run or --term 'query'")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
