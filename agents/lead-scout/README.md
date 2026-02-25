# Lead Scout - Google Maps Business Finder

Find businesses on Google Maps that don't have websites - perfect for lead generation.

## Features

- 🔍 Search Google Maps by location + industry
- 📊 Filter by rating, review count
- 🌐 Automatically detects if business has a website
- 💾 Export to JSON or CSV
- ⚡ Playwright-based scraping (fast & reliable)

## Installation

```bash
cd agents/lead-scout
pip install -r requirements.txt
playwright install chromium
```

## Usage

### Basic Search

```bash
python src/scrape.py \
  --location "San Francisco, CA" \
  --industry "plumber" \
  --max-results 50 \
  --output leads.json
```

### With Filters

```bash
python src/scrape.py \
  --location "Austin, TX" \
  --industry "restaurant" \
  --min-rating 4.0 \
  --min-reviews 20 \
  --max-results 100 \
  --format csv \
  --output austin-restaurants.csv
```

### Show Browser (for debugging)

```bash
python src/scrape.py \
  --location "Denver, CO" \
  --industry "dentist" \
  --show-browser
```

## Output Format

JSON output includes:

```json
{
  "scraped_at": "2026-02-24T17:30:00",
  "total_leads": 25,
  "leads": [
    {
      "name": "ABC Plumbing",
      "category": "Plumber",
      "rating": 4.5,
      "review_count": 42,
      "address": "123 Main St, San Francisco, CA",
      "phone": "(415) 555-0123",
      "has_website": false,
      "scraped_at": "2026-02-24T17:30:00"
    }
  ]
}
```

## Tips

- **Rate Limiting**: Scraper includes delays to avoid being blocked
- **Headless Mode**: Default is headless; use `--show-browser` to debug
- **Max Results**: Google Maps typically shows ~120 results per search
- **Location Specificity**: More specific locations = better results

## Common Industries

- `plumber`, `electrician`, `hvac`, `roofer`
- `restaurant`, `cafe`, `bakery`
- `dentist`, `chiropractor`, `lawyer`
- `hair salon`, `barber`, `nail salon`
- `auto repair`, `mechanic`, `body shop`

## Next Steps

After generating leads, use the **Demo Builder** agent to create demo websites for approved businesses.
