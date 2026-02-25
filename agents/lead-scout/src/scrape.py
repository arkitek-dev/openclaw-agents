#!/usr/bin/env python3
"""
Lead Scout - Google Maps Business Scraper
Finds businesses without websites for lead generation.
"""

import asyncio
import json
import re
import sys
from datetime import datetime
from typing import List, Dict, Optional
from urllib.parse import quote

from playwright.async_api import async_playwright, Page


class GoogleMapsScraper:
    def __init__(self, headless: bool = True, slow_mo: int = 100):
        self.headless = headless
        self.slow_mo = slow_mo
        self.leads = []

    async def search_businesses(
        self,
        location: str,
        industry: str,
        max_results: int = 50,
        min_rating: float = 0.0,
        min_reviews: int = 0
    ) -> List[Dict]:
        """Search Google Maps for businesses."""
        search_query = f"{industry} in {location}"
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                slow_mo=self.slow_mo
            )
            context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )
            page = await context.new_page()
            
            try:
                await self._navigate_to_maps(page, search_query)
                businesses = await self._extract_businesses(
                    page, max_results, min_rating, min_reviews
                )
                self.leads = businesses
                return businesses
            finally:
                await browser.close()

    async def _navigate_to_maps(self, page: Page, query: str):
        """Navigate to Google Maps with search query."""
        encoded_query = quote(query)
        url = f"https://www.google.com/maps/search/{encoded_query}"
        
        print(f"Navigating to Google Maps...")
        await page.goto(url, wait_until="networkidle")
        await asyncio.sleep(3)  # Wait for results to load

    async def _extract_businesses(
        self,
        page: Page,
        max_results: int,
        min_rating: float,
        min_reviews: int
    ) -> List[Dict]:
        """Extract business data from search results."""
        businesses = []
        processed_names = set()
        
        print("Extracting business listings...")
        
        while len(businesses) < max_results:
            # Get all visible business cards
            cards = await page.query_selector_all('[data-result-index]')
            
            for card in cards:
                if len(businesses) >= max_results:
                    break
                    
                try:
                    business = await self._parse_business_card(card)
                    
                    if not business or business['name'] in processed_names:
                        continue
                    
                    processed_names.add(business['name'])
                    
                    # Filter by rating and reviews
                    if business['rating'] < min_rating:
                        continue
                    if business['review_count'] < min_reviews:
                        continue
                    
                    # Check if it has a website
                    has_website = await self._check_website_exists(card, page)
                    business['has_website'] = has_website
                    
                    if not has_website:  # Only add businesses without websites
                        businesses.append(business)
                        print(f"Found lead: {business['name']} - {business['phone']}")
                    
                except Exception as e:
                    print(f"Error parsing card: {e}")
                    continue
            
            # Try to scroll for more results
            try:
                scroll_result = await self._scroll_for_more(page)
                if not scroll_result:
                    break
            except Exception:
                break
        
        return businesses

    async def _parse_business_card(self, card) -> Optional[Dict]:
        """Parse a single business card."""
        try:
            # Extract name
            name_elem = await card.query_selector("[data-result-index] h3, .fontHeadlineSmall")
            name = await name_elem.inner_text() if name_elem else "Unknown"
            
            # Extract rating
            rating_elem = await card.query_selector("span[role='img'][aria-label*='star']")
            rating = 0.0
            if rating_elem:
                rating_text = await rating_elem.get_attribute("aria-label")
                rating_match = re.search(r'(\d+\.?\d*)', rating_text)
                if rating_match:
                    rating = float(rating_match.group(1))
            
            # Extract review count
            review_elem = await card.query_selector("span[aria-label*='review']")
            review_count = 0
            if review_elem:
                review_text = await review_elem.get_attribute("aria-label")
                review_match = re.search(r'(\d+)', review_text.replace(",", ""))
                if review_match:
                    review_count = int(review_match.group(1))
            
            # Extract category
            category_elem = await card.query_selector("div[role='group'] div, .fontBodyMedium span")
            category = await category_elem.inner_text() if category_elem else ""
            
            # Extract address (from details panel or card)
            address = await self._extract_address(card)
            
            # Extract phone
            phone = await self._extract_phone(card)
            
            return {
                "name": name.strip(),
                "category": category.strip(),
                "rating": rating,
                "review_count": review_count,
                "address": address.strip(),
                "phone": phone.strip(),
                "has_website": False,
                "scraped_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error parsing business: {e}")
            return None

    async def _extract_address(self, card) -> str:
        """Extract address from business card."""
        try:
            # Look for address pattern in text
            text = await card.inner_text()
            lines = text.split('\n')
            for line in lines:
                if any(keyword in line.lower() for keyword in ['street', 'ave', 'rd', 'blvd', 'way', 'dr']):
                    return line
            return ""
        except:
            return ""

    async def _extract_phone(self, card) -> str:
        """Extract phone number from business card."""
        try:
            text = await card.inner_text()
            # Match phone number patterns
            phone_pattern = r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
            match = re.search(phone_pattern, text)
            return match.group(0) if match else ""
        except:
            return ""

    async def _check_website_exists(self, card, page: Page) -> bool:
        """Check if business has a website listed."""
        try:
            # Click on card to open details
            await card.click()
            await asyncio.sleep(2)
            
            # Look for website link
            website_elem = await page.query_selector("a[href^='http']")
            if website_elem:
                href = await website_elem.get_attribute("href")
                return href and not "google.com/maps" in href
            
            return False
        except:
            return False

    async def _scroll_for_more(self, page: Page) -> bool:
        """Scroll to load more results."""
        try:
            await page.evaluate("""
                const scrollable = document.querySelector('[role="main"]');
                if (scrollable) {
                    scrollable.scrollTop += 800;
                }
            """)
            await asyncio.sleep(1)
            return True
        except:
            return False

    def export_to_json(self, filepath: str):
        """Export leads to JSON file."""
        data = {
            "scraped_at": datetime.now().isoformat(),
            "total_leads": len(self.leads),
            "leads": self.leads
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Exported {len(self.leads)} leads to {filepath}")

    def export_to_csv(self, filepath: str):
        """Export leads to CSV file."""
        import csv
        
        if not self.leads:
            print("No leads to export")
            return
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=self.leads[0].keys())
            writer.writeheader()
            writer.writerows(self.leads)
        
        print(f"Exported {len(self.leads)} leads to {filepath}")


async def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Lead Scout - Find businesses without websites")
    parser.add_argument("--location", required=True, help="Location to search (e.g., 'San Francisco, CA')")
    parser.add_argument("--industry", required=True, help="Industry to search (e.g., 'plumber', 'restaurant')")
    parser.add_argument("--max-results", type=int, default=50, help="Maximum results to find")
    parser.add_argument("--min-rating", type=float, default=0.0, help="Minimum rating filter")
    parser.add_argument("--min-reviews", type=int, default=0, help="Minimum review count filter")
    parser.add_argument("--output", default="leads.json", help="Output file path")
    parser.add_argument("--format", choices=["json", "csv"], default="json", help="Output format")
    parser.add_argument("--headless", action="store_true", default=True, help="Run browser in headless mode")
    parser.add_argument("--show-browser", action="store_true", help="Show browser window")
    
    args = parser.parse_args()
    
    scraper = GoogleMapsScraper(
        headless=not args.show_browser,
        slow_mo=100
    )
    
    leads = await scraper.search_businesses(
        location=args.location,
        industry=args.industry,
        max_results=args.max_results,
        min_rating=args.min_rating,
        min_reviews=args.min_reviews
    )
    
    if args.format == "json":
        scraper.export_to_json(args.output)
    else:
        scraper.export_to_csv(args.output.replace('.json', '.csv'))
    
    print(f"\nFound {len(leads)} businesses without websites!")
    print(f"Output saved to: {args.output}")


if __name__ == "__main__":
    asyncio.run(main())