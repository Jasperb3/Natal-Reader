# Natal Reader

Natal Reader is an AI-powered astrological natal chart analysis system built with [crewAI](https://crewai.com). It generates personalized, in-depth natal chart interpretations by orchestrating multiple specialized AI agents through a sequential pipeline.

## Overview

Natal Reader takes birth data (date, time, and location) and produces a comprehensive astrological analysis including:

- **Detailed natal chart calculation** using the Immanuel library
- **Multi-tradition interpretation** combining Hellenistic, Psychological, and Humanistic astrology
- **Factual verification** of all planetary positions, aspects, and degrees
- **Professional PDF report** with chart wheel visualization
- **Email delivery** via Gmail draft

The system leverages RAG (Retrieval-Augmented Generation) with indexed astrology reference books stored in Qdrant vector database, enabling agents to retrieve authoritative astrological knowledge during analysis.

## Installation

Natal Reader requires Python >=3.12.9 <3.13. The project uses [UV](https://docs.astral.sh/uv/) for dependency management.

### 1. Install UV

```bash
pip install uv
```

### 2. Install Dependencies

Navigate to the project directory and install:

```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file in the project root with the following:

```bash
# LLM Providers
OPENAI_API_KEY=your_openai_api_key
GEMINI_API_KEY=your_gemini_api_key
GOOGLE_API_KEY=your_google_api_key

# Google Search & Maps (web search tool + birth location geocoding)
GOOGLE_SEARCH_API_KEY=your_google_search_api_key
SEARCH_ENGINE_ID=your_search_engine_id
GMAPS_API_KEY=your_google_maps_api_key

# Qdrant Local Configuration
QDRANT_LOCAL_URL=http://localhost:6333
QDRANT_LOCAL_API_KEY=your_qdrant_local_api_key
QDRANT_COLLECTION_NAME=your_qdrant_collection_name

# Gmail (for email delivery)
SENDER_EMAIL=your_gmail_address
# Follow Google OAuth setup to generate token.json
```

### 4. Set Up Local Qdrant

Natal Reader uses a local Qdrant instance for vector storage of astrology reference materials. To set up:

1. **Run Qdrant locally** via Docker:
   ```bash
   docker run -p 6333:6333 qdrant/qdrant
   ```

2. **Add credentials to `.env`**:
   ```bash
   QDRANT_LOCAL_URL=http://localhost:6333
   QDRANT_LOCAL_API_KEY=your_local_api_key  # optional if no auth configured
   ```

On first run, the `setup_qdrant` step will automatically index reference books from the `astro_docs/` directory into the local instance. (The top-level `docs/` directory holds project/engineering documentation, not astrology reference material.)

### 5. Configure Gmail OAuth (Optional)

For email delivery functionality:

1. Enable Gmail API in Google Cloud Console
2. Create OAuth 2.0 credentials
3. Run the OAuth flow to generate `token.json` in `src/natal_reader/utils/`

### 6. Run Tests (Optional)

The test suite covers pure-function/offline logic only (chart pattern detection,
RAG chunking, markdown tagging, report verification) — no LLM calls, so it runs
without API keys:

```bash
uv sync --group dev
.venv/bin/python -m pytest tests/ -v
```

## Project Structure

```
natal_reader/
├── src/natal_reader/
│   ├── crews/
│   │   ├── analysis_crew/     # Chart interpretation & report writing
│   │   ├── review_crew/       # Factual verification & enhancement
│   │   ├── formatting_crew/   # Unused — HTML markup now done by utils/markdown_tagger.py
│   │   └── gmail_crew/        # Email composition & delivery
│   ├── utils/
│   │   ├── immanuel_natal_chart.py   # Chart calculation with pre-computed patterns + get_chart_facts()
│   │   ├── kerykeion_chart_utils.py  # Chart wheel visualization
│   │   ├── report_verifier.py        # Deterministic factual verification against chart_facts
│   │   ├── markdown_tagger.py        # Deterministic HTML tagging for PDF styling
│   │   ├── chunking.py               # Heading-aware markdown chunking for the RAG pipeline
│   │   ├── qdrant_setup.py           # Vector DB indexing
│   │   ├── subject_selection.py      # Interactive CLI: select or create birth data
│   │   ├── decorators.py             # Timing & token tracking
│   │   └── models.py                 # Pydantic state management
│   ├── tools/
│   │   ├── qdrant_search_tool.py     # RAG retrieval
│   │   ├── gemini_search_tool.py     # Web search
│   │   └── gmail_tool_with_attachment.py
│   ├── subjects/              # Birth data JSON files (interactive selection/creation)
│   └── main.py                # Flow pipeline definition
├── astro_docs/                # Astrology reference books (RAG source)
├── docs/                      # Project/engineering documentation (audits, plans)
├── tests/                     # Offline pytest suite (no LLM calls)
├── outputs/                   # Generated reports & PDFs
├── crew_outputs/              # Intermediate crew task outputs
└── .env                       # Environment configuration
```

## Pipeline Architecture

Natal Reader executes a 9-step sequential pipeline via `NatalFlow`:

```
┌─────────────────┐
│ 1. setup_qdrant │ ─── Index astrology reference books into Qdrant
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ 2. get_natal_chart  │ ─── Calculate chart using Immanuel library
│      + patterns     │     (chart ruler, stelliums, mutual receptions, etc.)
└────────┬────────────┘
         │
         ▼
┌─────────────────────────┐
│ 3. generate_analysis    │ ─── AnalysisCrew: unified interpretation
│   (GPT-4.1, temp 0.4/0.7)│    combining Hellenistic, Psychological,
└────────┬────────────────┘    and Humanistic traditions (8,000-12,000 words)
         │
         ▼
┌─────────────────────────┐
│ 4. review_analysis      │ ─── ReviewCrew: critic (temp 0.2) + enhancer,
│   (Gemini Pro)           │     then deterministic verify_report() against
└────────┬────────────────┘    chart_facts, with a targeted correction pass
         │
         ▼
┌─────────────────────────┐
│ 5. format_analysis      │ ─── Deterministic markdown_tagger.tag_report()
│   (no LLM call)          │    applies HTML markup for PDF styling
└────────┬────────────────┘
         │
         ▼
┌───────────────────────────┐
│ 6. get_chart_image        │ ─── Generate chart wheel PNG
│   (Kerykeion)             │     via Kerykeion library
└────────┬──────────────────┘
         │
         ▼
┌─────────────────────────┐
│ 7. save_report          │ ─── Save markdown + convert to PDF
│   (WeasyPrint)          │
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│ 8. send_email           │ ─── Create Gmail draft with PDF
│   (GmailCrew)           │     attachment
└────────┬────────────────┘
         │
         ▼
┌─────────────────────────┐
│ 9. print_stats          │ ─── Log timing & token usage
└─────────────────────────┘
```

## Running the Project

Execute the pipeline from the project root using the `crewai` CLI (or the equivalent
`uv run` script — both invoke the same `kickoff()` entry point):

```bash
crewai run
# equivalent: uv run kickoff
# equivalent: uv run python src/natal_reader/main.py
```

To generate a diagram of the flow instead of running it:

```bash
uv run plot
```

The system will:
1. Prompt for subject selection — pick an existing birth data JSON from
   `src/natal_reader/subjects/`, or create a new one interactively (date, time,
   place — geocoded via `GMAPS_API_KEY`). Time of birth can be left blank or set
   to `unknown`, which switches the flow to an unknown-birth-time mode (see
   [Key Features](#key-features))
2. Execute the 9-step pipeline
3. Output a PDF report to `outputs/`
4. Create a Gmail draft for delivery

## Crews

Natal Reader uses three specialized AI crews, plus a deterministic formatting step:

| Crew | Model | Agents | Purpose |
|------|-------|--------|---------|
| **AnalysisCrew** | GPT-4.1 | interpreter, writer | Single-pass unified analysis combining Hellenistic, Psychological, and Humanistic traditions |
| **ReviewCrew** | Gemini Pro (critic: temp 0.2, enhancer: temp 0.7) | critic, enhancer | Factual verification of degrees/aspects + quality enhancement, followed by deterministic `verify_report()` |
| **GmailCrew** | GPT-4.1 | email_writer, gmail_drafter | Compose and draft email with PDF attachment |

HTML markup for PDF styling is applied by `utils/markdown_tagger.py` (no LLM call) —
the old `FormattingCrew` regenerated the entire report through an LLM a third time
just to inject `<span>` tags; `formatting_crew/` remains on disk but is unused.

### Analysis Crew

The core analysis crew produces an 8,000-12,000 word natal report with:

- **Chart overview**: shape, sect, Moon phase, element/modality balance
- **Core identity**: Ascendant, Sun, Moon synthesis
- **Planetary dynamics**: detailed interpretation of all planets, houses, aspects
- **Eclipse & syzygy influences**: karmic pattern indicators
- **Developmental themes**: psychological insights and growth arcs
- **Practical guidance**: actionable reflections
- **Glossary**: accessible definitions of technical terms

Temperature tuning: 0.4 for precise technical interpretation, 0.7 for creative narrative writing.

### Review Crew

Receives raw chart data alongside the analysis for factual verification:

- Validates all planetary degrees, aspects, and orbs
- Checks for fabricated or inaccurate placements
- Enhances clarity and emotional resonance
- Ensures consistency across all sections

## Key Features

### Deterministic Report Verification

Rather than trusting an LLM critic to check LLM-generated output (a known failure
mode — a creative-temperature model verifying its own claims), the review step
runs a deterministic pass:

- `get_chart_facts()` builds a structured dict (planet signs, planet houses in
  both Placidus and whole-sign, aspects, Ascendant sign, chart ruler, etc.) from
  the exact same chart data and dedup logic that renders the text fed to the LLM
  crews, so the two representations can't diverge.
- `verify_report()` regex-matches planet/sign, planet/house, and aspect claims in
  the final report against those facts and returns concrete mismatches. It's
  precision-over-recall: ambiguous sentences are skipped rather than flagged.
- On a mismatch, the flow runs one targeted correction kickoff of just the
  enhancer agent + `report_enhancement_task` (not the whole ReviewCrew), then
  re-verifies.

### Unknown Birth Time Handling

Birth time can be left blank or set to `unknown` during subject selection. When
this happens (`time_known = False` on the flow state):

- Houses, angle objects (Ascendant/MC/IC/Descendant), whole-sign houses, the
  chart ruler, house-based stelliums, and hemisphere balance are all omitted from
  the chart data and report.
- A `BIRTH TIME UNKNOWN` warning is prepended to the chart text/facts, and a Moon
  sign boundary caveat is added if the Moon changes sign on the birth date.
- The analysis and review tasks skip house/Ascendant/chart-ruler delineation and
  state the limitation in the report's Introduction.
- Chart wheel generation is skipped entirely, and the PDF gets a plain note in
  place of the chart image.

### Chart Calculation & Wheel Parity

The chart text (Immanuel) and the wheel (Kerykeion) are configured to agree:

- **House system**: Placidus in both. Inside the polar circle, where Placidus is
  undefined, both compute the cusps with Porphyry at the real latitude (the
  angles are unaffected), and the chart text adds a note saying so.
- **Aspects**: the same six in both (conjunction, opposition, square, trine,
  sextile, quincunx), set via `CHART_CONFIG.aspects` and Kerykeion's
  `ACTIVE_ASPECTS`; `report_verifier.ASPECT_TYPES` checks the same six.
  Immanuel 1.9's default of eleven is deliberately not used.
- **Immanuel 1.9 aspect rules**: angles and points (Asc, MC, Vertex, Part of
  Fortune, nodes) form every aspect, not just conjunctions; Desc, IC and the
  south nodes form none; Asc–MC and node–node pairs are skipped; applying vs
  separating uses both objects' speeds.
- **Kerykeion 6 wheel**: flat orbs (`point_orb_adjustments={}`), aspects to the
  axes only within 1° (`axis_orb_limit=1`, as in Kerykeion 4), and the
  `"classic"` style. Desc, IC and the true south node keep their glyphs but get
  no aspect lines (`UNASPECTED_POINTS`), matching Immanuel 1.9's unaspected
  objects.

### Pre-computed Chart Patterns

The chart calculation step identifies key patterns upfront:

- **Chart ruler**: traditional ruler of Ascendant with sign, house, dignity, sect
- **Stelliums**: 3+ planet groupings by sign and house
- **Hemisphere balance**: eastern/western, northern/southern distribution
- **Mutual receptions**: planets in each other's domiciles
- **Tight aspects**: aspects within 2° of exact (actual separation, not the allowed orb) for prioritized interpretation

### RAG Pipeline

Astrology reference books are:
1. Chunked heading-aware (split on headings first, then a 1500-char window per section, each chunk prefixed with its source + heading path)
2. Embedded using Gemini `gemini-embedding-001`, batched 100 chunks/call
3. Stored in Qdrant (similarity threshold: 0.5, limit: 8 results)
4. Queried by agents during analysis for authoritative interpretations

Transit-focused books live in `astro_docs/transits/` and are excluded from indexing. To fully re-chunk and re-embed the corpus after a chunking change, run `Setup.reindex_all()` manually (not automatic — it re-embeds everything, which costs API quota/time).

### Token & Timing Tracking

All steps are decorated with `@track_token_usage` and `@timeit` decorators, logging:
- Per-step execution time
- Token consumption by model
- Cumulative pipeline statistics

## Configuration

### Subject Data

Birth data is stored as JSON files in `src/natal_reader/subjects/`. At startup,
`subject_selection.py` lets you either pick an existing file from that directory
or create a new one interactively — it prompts for date, time (blank/`unknown`
supported), and place of birth, geocoding the location via `GMAPS_API_KEY`, and
saves the result as a new subject JSON for reuse.

```json
{
  "name": "Subject Name",
  "date_of_birth": "1990-01-01",
  "time_of_birth": "12:00",
  "place_of_birth": "City, Country",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "email": "subject@example.com"
}
```

Note: `email` is optional — if omitted, the Gmail draft will be created without a recipient address.

### Agent & Task Configuration

Each crew defines agents and tasks in YAML configs:

- `src/natal_reader/crews/*/config/agents.yaml` — agent roles, goals, backstories
- `src/natal_reader/crews/*/config/tasks.yaml` — task descriptions, expected outputs

## Dependencies

Key libraries:

| Package | Purpose |
|---------|---------|
| `crewai` | Multi-agent orchestration framework |
| `immanuel` (1.9) | Natal chart calculation (Swiss Ephemeris via `pysweph`), per-chart `Config` |
| `kerykeion` (6.1) | Chart wheel visualization (`libephemeris` backend) |
| `qdrant-client` (~=1.14.3) | Vector database for RAG — pinned because crewai ≥1.15.42 hard-depends on `qdrant-client~=1.14.3` |
| `md2pdf` (5.x) + `weasyprint` | Markdown → PDF. md2pdf 5 uses Python-Markdown, which needs a blank line before a list; `convert_to_pdf.separate_lists()` adds it |
| `google-genai` | Gemini embeddings & search |
| `pydantic` | State management & validation |

Only one Swiss Ephemeris binding may be installed: `pysweph` (pulled in by
immanuel). Don't install kerykeion's `swiss`/`all` extras or `pyswisseph` —
both ship the same `swisseph` extension module and overwrite each other, and
`pyswisseph` returns 12 house cusps where `pysweph` returns 13.

## Output

The pipeline generates:

- **Natal report PDF** — `outputs/{timestamp}/natal_report.pdf`
- **Chart wheel PNG** — `outputs/{timestamp}/natal_chart.png`
- **Intermediate markdown** — `crew_outputs/{timestamp}/`
- **Timing logs** — `timings/{timestamp}.txt`
- **Token usage** — logged to console and timing files

## Troubleshooting

### API Key Errors

Ensure all required keys are set in `.env`. Verify with:

```bash
echo $OPENAI_API_KEY
```

### Qdrant Connection Failed

Check Qdrant is running and accessible:

```bash
curl http://localhost:6333
```

### Gmail OAuth Issues

Delete `token.json` and re-run the OAuth flow to refresh credentials.

### Chart Calculation Errors

Verify birth data coordinates are valid. Check Immanuel library ephemeris files are installed.

## License

This project is for personal and research use.
