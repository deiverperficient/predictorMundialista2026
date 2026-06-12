# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**World Cup 2026 FIFA Prediction Agent** — a single-page web app where Claude AI (via Portkey Gateway) predicts football match outcomes with exact scores. The UI is in Spanish and targets the 2026 FIFA World Cup (USA/Canada/Mexico).

## Running the Application

```bash
# 1. Configure API key
cp .env.example .env
# Edit .env and set PORTKEY_API_KEY

# 2. Start the proxy server (handles CORS for the Portkey gateway)
python proxy.py
# Proxy runs on http://localhost:3000

# 3. Open mundial_predictor.html directly in a browser
```

There is no build step, no npm, no compilation. The entire frontend is a self-contained `mundial_predictor.html` file.

## Architecture

**Two files do all the work:**

- `mundial_predictor.html` — 912-line monolithic file containing all HTML, CSS, and JavaScript for the SPA.
- `proxy.py` — 89-line Python HTTP server that forwards requests to Portkey Gateway and handles CORS.

**Data flow for a prediction:**
1. User clicks "Analizar Jornada Siguiente" → frontend calls Claude with `web_search_20250305` tool to find upcoming fixtures.
2. Claude returns a JSON array of match objects (teams, flags, rankings, kick-off times).
3. For each match, a separate Claude call predicts the exact score (also uses web search for live tournament data).
4. Each prediction card updates immediately on arrival (not batched).
5. A summary banner aggregates stats (matches analyzed, expected points, average confidence).

**State:** Three global JS variables — `currentPhase` ("grupos" | "eliminatorias"), `matchesData` (array), `customOpen` (boolean). No persistence between sessions.

## Key Technical Decisions

- **No framework**: Vanilla JS/HTML/CSS. Adding a framework would require a build step and complicates deployment.
- **Python proxy**: Required because the browser cannot call the Portkey external gateway directly due to CORS.
- **JSON-only Claude responses**: Prompts explicitly instruct Claude to return raw JSON with no markdown fences. Parsing failures fall back to default predictions gracefully.
- **Web search baked in**: Claude is given the `web_search_20250305` tool so predictions use live tournament standings and news.
- **Scoring adapts to phase**: Group stage = 10 pts max; Knockout = 20 pts max. The active phase is tracked in `currentPhase`.
- **Model is hardcoded**: `claude-sonnet-4-20250514` is embedded directly in the JS fetch calls — update it there if the model changes.

## Manual Match Input Format

Users can bypass auto-search and type matches directly:
```
Colombia vs Brasil, Argentina vs España
```
The JS regex parses "Team1 vs Team2" / "Team1 VS Team2" separated by commas or newlines.

## Code Comments

- Always add comments to all JavaScript functions and complex logic blocks.
- Comment any non-obvious behavior: regex patterns, API response parsing, async sequencing, state mutations.
- Use single-line comments (`//`) placed directly above the code they describe.

## Portkey / API Configuration

- The proxy reads `PORTKEY_API_KEY` from `.env` at startup and validates it before accepting requests.
- All Claude API calls are routed through `http://localhost:3000/v1/messages`.
- Virtual key and provider (`anthropic`) are embedded in `proxy.py`'s forwarded headers.
