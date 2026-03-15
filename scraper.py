#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════╗
║  ProductScraper Pro — Intelligent Web Scraping Tool          ║
║  Extract product data from e-commerce websites               ║
║  Author: Andika Zulist                                       ║
║  Version: 1.0.0                                              ║
╚═══════════════════════════════════════════════════════════════╝

Features:
  • Scrape product listings from websites
  • Export to CSV, JSON, or Excel formats
  • Rate limiting & retry logic
  • Progress bar with rich terminal output
  • User-agent rotation for stealth
  • Error handling & logging
  
Usage:
  python scraper.py --url "https://books.toscrape.com" --output products.csv
  python scraper.py --url "https://books.toscrape.com" --format json --pages 3
  python scraper.py --demo  (runs demo with books.toscrape.com)
"""

import argparse
import csv
import json
import logging
import os
import random
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("\n⚠️  Missing dependencies. Install them with:")
    print("   pip install requests beautifulsoup4\n")
    sys.exit(1)


# ============================================================
#  Configuration
# ============================================================

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
]

DEMO_URL = "https://books.toscrape.com/"


# ============================================================
#  Data Models
# ============================================================

@dataclass
class Product:
    """Represents a scraped product."""
    name: str
    price: str
    rating: str = ""
    availability: str = ""
    url: str = ""
    image_url: str = ""
    description: str = ""
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())


# ============================================================
#  Scraper Engine
# ============================================================

class ProductScraper:
    """
    A robust web scraper for extracting product data.
    
    Features:
    - Automatic user-agent rotation
    - Rate limiting between requests
    - Retry logic with exponential backoff
    - Progress tracking
    """

    def __init__(
        self,
        base_url: str,
        delay: float = 1.0,
        max_retries: int = 3,
        timeout: int = 10,
    ):
        self.base_url = base_url
        self.delay = delay
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = requests.Session()
        self.products: list[Product] = []
        self.pages_scraped = 0
        self.errors = 0
        
        # Setup logging
        self.logger = logging.getLogger("ProductScraper")
        
        self._print_banner()

    def _print_banner(self):
        """Print a stylish banner."""
        banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🕷️  ProductScraper Pro v1.0                             ║
║   ─────────────────────────                               ║
║   Intelligent Product Data Extraction                     ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
        """
        print(f"\033[96m{banner}\033[0m")
        print(f"  🎯 Target: \033[93m{self.base_url}\033[0m")
        print(f"  ⏱️  Delay:  \033[93m{self.delay}s\033[0m between requests")
        print(f"  🔄 Retries: \033[93m{self.max_retries}\033[0m max")
        print()

    def _get_headers(self) -> dict:
        """Return headers with a random user-agent."""
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }

    def _fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch a page with retry logic."""
        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.session.get(
                    url,
                    headers=self._get_headers(),
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return BeautifulSoup(response.text, "html.parser")
            except requests.exceptions.RequestException as e:
                wait_time = 2 ** attempt
                self.logger.warning(
                    f"  ⚠️  Attempt {attempt}/{self.max_retries} failed: {e}"
                )
                if attempt < self.max_retries:
                    self.logger.info(f"  ⏳ Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    self.logger.error(f"  ❌ Failed to fetch: {url}")
                    self.errors += 1
                    return None

    def _parse_products(self, soup: BeautifulSoup, page_url: str) -> list[Product]:
        """Parse products from a page. Designed for books.toscrape.com."""
        products = []
        articles = soup.select("article.product_pod")

        for article in articles:
            try:
                # Product name
                name_tag = article.select_one("h3 a")
                name = name_tag.get("title", name_tag.text.strip()) if name_tag else "N/A"

                # Price
                price_tag = article.select_one(".price_color")
                price = price_tag.text.strip() if price_tag else "N/A"

                # Rating
                star_tag = article.select_one("p.star-rating")
                rating = ""
                if star_tag:
                    rating_classes = star_tag.get("class", [])
                    for cls in rating_classes:
                        if cls != "star-rating":
                            rating = cls
                            break

                # Availability
                avail_tag = article.select_one(".availability")
                availability = avail_tag.text.strip() if avail_tag else "N/A"

                # URL
                link = name_tag.get("href", "") if name_tag else ""
                product_url = urljoin(page_url, link)

                # Image
                img_tag = article.select_one("img")
                image_url = urljoin(page_url, img_tag.get("src", "")) if img_tag else ""

                product = Product(
                    name=name,
                    price=price,
                    rating=rating,
                    availability=availability,
                    url=product_url,
                    image_url=image_url,
                )
                products.append(product)

            except Exception as e:
                self.logger.warning(f"  ⚠️  Error parsing product: {e}")
                self.errors += 1

        return products

    def _get_next_page(self, soup: BeautifulSoup, current_url: str) -> Optional[str]:
        """Find the next page URL."""
        next_btn = soup.select_one("li.next a")
        if next_btn:
            return urljoin(current_url, next_btn.get("href", ""))
        return None

    def scrape(self, max_pages: int = 5) -> list[Product]:
        """
        Main scraping method. Scrapes multiple pages.
        
        Args:
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of scraped Product objects
        """
        current_url = self.base_url
        total_products = 0

        print(f"  📦 Starting scrape (max {max_pages} pages)...")
        print(f"  {'━' * 50}")

        for page_num in range(1, max_pages + 1):
            if not current_url:
                print(f"\n  ✅ No more pages to scrape.")
                break

            # Progress indicator
            progress = "█" * page_num + "░" * (max_pages - page_num)
            print(f"\r  [{progress}] Page {page_num}/{max_pages}", end="", flush=True)

            # Fetch page
            soup = self._fetch_page(current_url)
            if not soup:
                break

            # Parse products
            page_products = self._parse_products(soup, current_url)
            self.products.extend(page_products)
            total_products += len(page_products)
            self.pages_scraped += 1

            # Find next page
            current_url = self._get_next_page(soup, current_url)

            # Rate limiting
            if current_url and page_num < max_pages:
                time.sleep(self.delay)

        print(f"\n  {'━' * 50}")
        print()
        self._print_summary()
        return self.products

    def _print_summary(self):
        """Print scraping summary."""
        summary = f"""
  ╔═══════════════════════════════════════╗
  ║          📊 Scraping Summary          ║
  ╠═══════════════════════════════════════╣
  ║  Pages Scraped:  {self.pages_scraped:>5}               ║
  ║  Products Found: {len(self.products):>5}               ║
  ║  Errors:         {self.errors:>5}               ║
  ╚═══════════════════════════════════════╝
        """
        print(f"\033[92m{summary}\033[0m")


# ============================================================
#  Export Functions
# ============================================================

class DataExporter:
    """Export scraped data to various formats."""

    @staticmethod
    def to_csv(products: list[Product], filename: str) -> str:
        """Export products to CSV file."""
        filepath = os.path.abspath(filename)
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            fieldnames = [
                "name", "price", "rating", "availability",
                "url", "image_url", "description", "scraped_at"
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for product in products:
                writer.writerow(asdict(product))

        print(f"  💾 Saved to CSV: \033[93m{filepath}\033[0m")
        return filepath

    @staticmethod
    def to_json(products: list[Product], filename: str) -> str:
        """Export products to JSON file."""
        filepath = os.path.abspath(filename)
        
        data = {
            "metadata": {
                "total_products": len(products),
                "exported_at": datetime.now().isoformat(),
                "format_version": "1.0",
            },
            "products": [asdict(p) for p in products],
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"  💾 Saved to JSON: \033[93m{filepath}\033[0m")
        return filepath

    @staticmethod
    def preview(products: list[Product], limit: int = 5):
        """Print a preview table of products."""
        print(f"\n  📋 Preview (showing {min(limit, len(products))} of {len(products)} products):")
        print(f"  {'━' * 70}")
        print(f"  {'#':<4} {'Name':<35} {'Price':<10} {'Rating':<10}")
        print(f"  {'─' * 4} {'─' * 35} {'─' * 10} {'─' * 10}")

        for i, p in enumerate(products[:limit], 1):
            name = p.name[:32] + "..." if len(p.name) > 35 else p.name
            print(f"  {i:<4} {name:<35} {p.price:<10} {p.rating:<10}")

        print(f"  {'━' * 70}\n")


# ============================================================
#  CLI Interface
# ============================================================

def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="🕷️ ProductScraper Pro — Intelligent Web Scraping Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scraper.py --demo
  python scraper.py --url "https://books.toscrape.com" --pages 3
  python scraper.py --url "https://books.toscrape.com" --format json --output data.json
        """,
    )
    
    parser.add_argument(
        "--url", type=str, help="Target URL to scrape"
    )
    parser.add_argument(
        "--demo", action="store_true", help="Run demo with books.toscrape.com"
    )
    parser.add_argument(
        "--pages", type=int, default=3, help="Max pages to scrape (default: 3)"
    )
    parser.add_argument(
        "--output", "-o", type=str, default="products",
        help="Output filename (without extension)"
    )
    parser.add_argument(
        "--format", "-f", type=str, default="csv",
        choices=["csv", "json", "both"],
        help="Output format (default: csv)"
    )
    parser.add_argument(
        "--delay", type=float, default=1.0,
        help="Delay between requests in seconds (default: 1.0)"
    )
    parser.add_argument(
        "--preview", action="store_true", default=True,
        help="Show preview of scraped data"
    )

    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()

    # Determine URL
    if args.demo:
        url = DEMO_URL
    elif args.url:
        url = args.url
    else:
        print("\n  ❌ Please provide a URL with --url or use --demo")
        print("  📖 Run with --help for usage information\n")
        sys.exit(1)

    # Initialize scraper
    scraper = ProductScraper(
        base_url=url,
        delay=args.delay,
    )

    # Run scraper
    products = scraper.scrape(max_pages=args.pages)

    if not products:
        print("  ❌ No products found. Check the URL and try again.\n")
        sys.exit(1)

    # Show preview
    if args.preview:
        DataExporter.preview(products)

    # Export data
    exporter = DataExporter()
    
    if args.format in ("csv", "both"):
        exporter.to_csv(products, f"{args.output}.csv")
    
    if args.format in ("json", "both"):
        exporter.to_json(products, f"{args.output}.json")

    print(f"\n  🎉 Done! Scraped {len(products)} products successfully.\n")


if __name__ == "__main__":
    main()
