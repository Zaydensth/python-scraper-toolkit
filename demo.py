#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════╗
║  ScraperToolkit Demo — Interactive Showcase                   ║
║  Demonstrates all scraping capabilities                       ║
║  Author: Andika Zulist                                       ║
╚═══════════════════════════════════════════════════════════════╝

Run this script to see all features in action:
  python demo.py
"""

import os
import sys
import time

# Colors
CYAN = '\033[96m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BOLD = '\033[1m'
DIM = '\033[2m'
RESET = '\033[0m'


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def slow_print(text, delay=0.02):
    """Print text with typewriter effect."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def wait_for_key(msg="Press Enter to continue..."):
    input(f"\n  {DIM}{msg}{RESET}")


def print_header():
    clear_screen()
    header = f"""
{CYAN}╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   🧰  ScraperToolkit — Portfolio Demo                        ║
║   ───────────────────────────────                             ║
║   A collection of professional web scraping tools             ║
║   Built by Andika Zulist                                      ║
║                                                               ║
║   Tools included:                                             ║
║   • ProductScraper Pro — E-commerce data extraction           ║
║   • JobHunter — Freelance job search from multiple sources    ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝{RESET}
    """
    print(header)


def show_menu():
    """Show the interactive menu."""
    print(f"  {BOLD}Choose a demo:{RESET}")
    print()
    print(f"  {GREEN}[1]{RESET} 🕷️  ProductScraper — Scrape books.toscrape.com")
    print(f"  {GREEN}[2]{RESET} 🎯  JobHunter — Search freelance jobs (RemoteOK)")
    print(f"  {GREEN}[3]{RESET} 📊  Show all capabilities summary")
    print(f"  {GREEN}[4]{RESET} 📖  View README / documentation")
    print(f"  {RED}[0]{RESET} 🚪  Exit")
    print()
    
    choice = input(f"  {YELLOW}➤ Enter choice (0-4): {RESET}").strip()
    return choice


def demo_product_scraper():
    """Run the product scraper demo."""
    clear_screen()
    print(f"\n  {CYAN}{BOLD}═══ Demo 1: ProductScraper Pro ═══{RESET}\n")
    slow_print(f"  {DIM}This demo scrapes product data from books.toscrape.com,")
    slow_print(f"  a safe practice website designed for web scraping.{RESET}")
    print()
    
    wait_for_key("Press Enter to start scraping...")
    print()
    
    try:
        # Import and run the scraper
        from scraper import ProductScraper, DataExporter
        
        scraper = ProductScraper(
            base_url="https://books.toscrape.com/",
            delay=0.5,
        )
        
        products = scraper.scrape(max_pages=2)
        
        if products:
            DataExporter.preview(products, limit=8)
            
            # Save outputs
            output_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(output_dir, "demo_products.csv")
            json_path = os.path.join(output_dir, "demo_products.json")
            
            DataExporter.to_csv(products, csv_path)
            DataExporter.to_json(products, json_path)
            
            print(f"\n  {GREEN}✅ Product scraping demo complete!{RESET}")
            print(f"  📁 Output files saved in: {YELLOW}{output_dir}{RESET}")
        else:
            print(f"\n  {RED}❌ Could not fetch products. Check your internet connection.{RESET}")
            
    except ImportError as e:
        print(f"\n  {RED}❌ Missing dependencies: {e}{RESET}")
        print(f"  Run: pip install requests beautifulsoup4")
    except Exception as e:
        print(f"\n  {RED}❌ Error: {e}{RESET}")
    
    wait_for_key()


def demo_job_hunter():
    """Run the job hunter demo."""
    clear_screen()
    print(f"\n  {CYAN}{BOLD}═══ Demo 2: JobHunter — Freelance Job Search ═══{RESET}\n")
    slow_print(f"  {DIM}This demo searches for freelance jobs from RemoteOK API.")
    slow_print(f"  It filters by keywords relevant to our skills.{RESET}")
    print()
    
    # Let user choose search keywords
    print(f"  {BOLD}Suggested search keywords:{RESET}")
    print(f"  {GREEN}[1]{RESET} python")
    print(f"  {GREEN}[2]{RESET} web scraping")
    print(f"  {GREEN}[3]{RESET} javascript")
    print(f"  {GREEN}[4]{RESET} data")
    print(f"  {GREEN}[5]{RESET} Custom keyword")
    print()
    
    choice = input(f"  {YELLOW}➤ Choose (1-5): {RESET}").strip()
    
    keyword_map = {
        "1": ["python"],
        "2": ["scraping", "automation"],
        "3": ["javascript", "react"],
        "4": ["data", "analytics"],
    }
    
    if choice == "5":
        custom = input(f"  {YELLOW}➤ Enter keyword: {RESET}").strip()
        keywords = [custom] if custom else ["python"]
    else:
        keywords = keyword_map.get(choice, ["python"])
    
    print(f"\n  🔍 Searching for: {YELLOW}{', '.join(keywords)}{RESET}")
    print()
    
    try:
        from job_scraper import JobSearch, display_jobs, JobExporter
        
        search = JobSearch()
        jobs = search.search(
            keywords=keywords,
            source="remoteok",
            max_results=15,
        )
        
        display_jobs(jobs)
        
        if jobs:
            JobExporter.print_summary(jobs)
            
            # Save outputs
            output_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(output_dir, "demo_jobs.csv")
            
            JobExporter.to_csv(jobs, csv_path)
            
            print(f"\n  {GREEN}✅ Job search demo complete!{RESET}")
            print(f"  📁 Results saved to: {YELLOW}{csv_path}{RESET}")
        
    except ImportError as e:
        print(f"\n  {RED}❌ Missing dependency: {e}{RESET}")
        print(f"  Run: pip install requests")
    except Exception as e:
        print(f"\n  {RED}❌ Error: {e}{RESET}")
    
    wait_for_key()


def show_capabilities():
    """Show all toolkit capabilities."""
    clear_screen()
    print(f"""
  {CYAN}{BOLD}═══ ScraperToolkit — Full Capabilities ═══{RESET}

  {BOLD}📦 ProductScraper Pro{RESET}
  ────────────────────
  • Scrape product listings from e-commerce sites
  • Extract: name, price, rating, availability, images
  • Pagination support (multi-page scraping)
  • User-agent rotation for stealth
  • Rate limiting & exponential retry
  • Export to CSV, JSON
  • Progress bar & rich terminal output

  {BOLD}🎯 JobHunter{RESET}
  ────────────
  • Search remote freelance jobs
  • Sources: RemoteOK API, Hacker News
  • Filter by keywords (python, react, etc.)
  • Filter by minimum salary
  • Skill demand analysis (tag frequency)
  • Salary insights (range, average, max)
  • Export results to CSV, JSON
  • Color-coded terminal display

  {BOLD}🛠️ Technical Highlights{RESET}
  ───────────────────────
  • Python 3.8+ compatible
  • Type hints throughout
  • Dataclass-based models
  • Session management (connection reuse)
  • Comprehensive error handling
  • CLI with argparse
  • Modular architecture (easy to extend)
  • Respects rate limits & robots.txt
    """)
    wait_for_key()


def show_readme():
    """Display README content."""
    clear_screen()
    readme_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, "r") as f:
            content = f.read()
        print(f"\n{content}")
    else:
        print(f"\n  {RED}README.md not found.{RESET}")
    wait_for_key()


def main():
    """Main interactive demo loop."""
    while True:
        print_header()
        choice = show_menu()
        
        if choice == "1":
            demo_product_scraper()
        elif choice == "2":
            demo_job_hunter()
        elif choice == "3":
            show_capabilities()
        elif choice == "4":
            show_readme()
        elif choice == "0":
            print(f"\n  {GREEN}👋 Thanks for checking out ScraperToolkit!{RESET}")
            print(f"  {DIM}Built by Andika Zulist — Available for freelance work!{RESET}\n")
            break
        else:
            print(f"  {RED}Invalid choice. Try again.{RESET}")
            time.sleep(1)


if __name__ == "__main__":
    main()
