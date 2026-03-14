# AutoLanding

Agentic pipeline that finds Argentine businesses on Google Places, scrapes their websites,
analyzes UX via Claude, generates improved landing pages via v0, and sends outreach emails.

## Pipeline

```
Search Term Agent → Google Places Scraper → Playwright Crawler →
UX Analyst Agent → Landing Generator (v0) → Email Outreach
```

| Step | Module | What it does |
|------|--------|-------------|
| 1 | `agents/search_term_agent` | Generates 200+ search terms via Claude, writes `search_terms.md` |
| 2 | `scrapers/google_places` | Queries Google Places textSearch API, upserts businesses into DB |
| 3 | `crawlers/site_crawler` | Playwright headless crawl: screenshots, HTML, email extraction |
| 4–5 | `agents/ux_agent` | Claude-powered UX analysis + v0 prompt generation |
| 6 | `generators/landing_gen` | Generates landing page HTML via v0 API (Claude fallback) |
| 7 | `outreach/email` | Sends before/after comparison emails via SendGrid |
| 8 | `pipeline/orchestrator` | Chains all steps, shows status, supports resume |

## Setup

### 1. Create virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
playwright install chromium
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `GOOGLE_PLACES_API_KEY` | Yes | Google Places API (New) key |
| `ANTHROPIC_API_KEY` | Steps 1,4,6 | Claude API key |
| `V0_API_KEY` | Step 6 | v0.dev API key (falls back to Claude) |
| `SENDGRID_API_KEY` | Step 7 | SendGrid API key |
| `SENDGRID_FROM_EMAIL` | Step 7 | Sender email address |
| `BASE_DEMO_DOMAIN` | Step 6 | Domain for deployed demos |
| `SERVER_DEPLOY_PATH` | Step 6 | Local path for HTML output |

### 3. Create the database and run migrations

```bash
createdb web_generator
alembic upgrade head
```

### 4. Verify tables

```bash
psql web_generator -c "\dt"
```

You should see: `businesses`, `crawl_results`, `ux_analyses`, `landing_pages`, `outreach_attempts`.

## Usage

### Individual steps

```bash
# Step 1 — Generate search terms
python -m autolanding.agents.search_term_agent

# Step 2 — Scrape Google Places
python -m autolanding.scrapers.google_places --run          # all unchecked terms
python -m autolanding.scrapers.google_places --term "restaurante Mendoza"

# Step 3 — Crawl websites
python -m autolanding.crawlers.site_crawler --run --limit 50
python -m autolanding.crawlers.site_crawler --business-id 123

# Step 4–5 — UX analysis
python -m autolanding.agents.ux_agent --run --limit 50
python -m autolanding.agents.ux_agent --business-id 123

# Step 6 — Generate landing pages
python -m autolanding.generators.landing_gen --run --limit 20
python -m autolanding.generators.landing_gen --business-id 123

# Step 7 — Send outreach emails
python -m autolanding.outreach.email --run --limit 20
python -m autolanding.outreach.email --business-id 123
```

### Orchestrator

```bash
python -m autolanding.pipeline.orchestrator --status        # counts per status
python -m autolanding.pipeline.orchestrator --run-all       # full pipeline
python -m autolanding.pipeline.orchestrator --from crawl    # resume from a step
```

## Project Structure

```
autolanding/
├── config/settings.py              # Pydantic settings from .env
├── db/
│   ├── models.py                   # SQLAlchemy models (5 tables)
│   ├── session.py                  # DB session management
│   ├── seed.py                     # City/category reference data
│   └── migrations/                 # Alembic migrations
├── agents/
│   ├── search_term_agent.py        # Claude-powered search term generation
│   └── ux_agent.py                 # UX analysis + v0 prompt builder
├── scrapers/google_places.py       # Google Places textSearch API
├── crawlers/site_crawler.py        # Async Playwright crawler
├── generators/landing_gen.py       # v0 API + Claude fallback HTML gen
├── outreach/email.py               # SendGrid email outreach
└── pipeline/orchestrator.py        # Pipeline coordinator CLI
screenshots/                        # Crawled & generated page screenshots
search_terms.md                     # Generated search terms (checkbox list)
```

## Database Schema

- **businesses** — place_id, name, address, phone, email, website_url, status
- **crawl_results** — raw_html, visible_text, screenshot_path, emails_found, error
- **ux_analyses** — issues, recommendations, v0_prompt
- **landing_pages** — raw_html, deploy_path, deploy_url
- **outreach_attempts** — email_to, sent_at, opened_at, replied_at, converted

Business status flow: `new → crawled → analyzed → generated → outreach_sent → converted`

## Linting

```bash
ruff check autolanding/
black --check autolanding/
```
