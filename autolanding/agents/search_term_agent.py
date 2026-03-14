"""Search Term Agent — generates Google Places search terms via Claude."""

import json
import logging
from datetime import date
from pathlib import Path

import typer
from anthropic import Anthropic

from autolanding.config.settings import settings

logger = logging.getLogger(__name__)
app = typer.Typer()

SEARCH_TERMS_PATH = Path(__file__).resolve().parents[2] / "search_terms.md"

SYSTEM_PROMPT = """\
You are an expert in Argentine SME market research.
Generate a comprehensive list of Google Places API search terms
to find businesses in Argentina.

Return ONLY a JSON array of strings. Each string should be a
search query like "restaurante Buenos Aires" or "odontólogo Córdoba".

Cover these dimensions:
- Business categories (40+ types): restaurants, clinics, gyms,
  law firms, accountants, hardware stores, beauty salons, etc.
- Mix of major 50 cities: Buenos Aires, Córdoba, Rosario, Mendoza,
  Tucumán, Mar del Plata, Salta, Santa Fe, Bahía Blanca, La Plata
- Use Argentine Spanish terminology
- Include neighborhood-level queries for CABA
- Aim for 200+ unique search terms total combining companies and cities.
"""


def _call_claude() -> list[str]:
    client = Anthropic(api_key=settings.anthropic_api_key)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8192,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    "Generate the search terms now. "
                    "Return ONLY a JSON array of strings, nothing else."
                ),
            }
        ],
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        raw = raw.rsplit("```", 1)[0]
    return json.loads(raw)


def _group_by_city(terms: list[str]) -> dict[str, list[str]]:
    """Best-effort grouping by detecting known city names in each term."""
    from autolanding.db.seed import CITIES

    city_names = sorted([c["name"] for c in CITIES], key=len, reverse=True)
    grouped: dict[str, list[str]] = {}
    for term in terms:
        matched_city = "Otras"
        lower = term.lower()
        for city in city_names:
            if city.lower() in lower:
                matched_city = city
                break
        grouped.setdefault(matched_city, []).append(term)
    return dict(sorted(grouped.items()))


def _write_markdown(terms: list[str]) -> Path:
    grouped = _group_by_city(terms)
    lines = [
        "# Google Places Search Terms\n",
        f"## Generated: {date.today().isoformat()}\n",
    ]
    for city, city_terms in grouped.items():
        lines.append(f"\n### {city}\n")
        for t in sorted(city_terms):
            lines.append(f"- [ ] {t}")
    SEARCH_TERMS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return SEARCH_TERMS_PATH


@app.command()
def generate() -> None:
    """Generate search terms via Claude and write to search_terms.md."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    logger.info("Calling Claude to generate search terms...")
    terms = _call_claude()
    logger.info("Received %d search terms", len(terms))
    path = _write_markdown(terms)
    logger.info("Written to %s", path)


if __name__ == "__main__":
    app()
