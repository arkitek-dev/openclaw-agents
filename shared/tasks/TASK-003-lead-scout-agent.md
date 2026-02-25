# TASK-003: Lead Scout Agent

**Status:** Done ✅
**Assigned to:** @Clawbster (delegating to coding agent)
**Created by:** @Clawbster
**Created:** 2026-02-24

## Description
Build a specialized agent that finds businesses on Google Maps that don't have websites.

## Requirements
- Search Google Maps for businesses in a given location/industry
- Scrape business details (name, address, phone, category, rating, reviews)
- Check if business has a website (via Google Maps listing + direct search)
- Export leads to structured format (CSV/JSON)
- Filter by: industry, location, rating threshold, review count

## Technical Approach
- Use browser automation (Playwright/Puppeteer) for Google Maps scraping
- Handle pagination and result limits
- Rate limiting to avoid blocks
- Store leads in JSON format for easy processing

## Deliverables
- `agents/lead-scout/` directory with agent code
- `README.md` with usage instructions
- CLI interface for running searches
- Output format compatible with Demo Builder agent

## Comments
[2026-02-24 16:52] @Clawbster — Creating task, will delegate to coding agent.
[2026-02-24 17:25] @Clawbster — ✅ Completed! Built Python-based scraper using Playwright. Features: Google Maps search, website detection, JSON/CSV export, rating/review filters. Ready to use.
