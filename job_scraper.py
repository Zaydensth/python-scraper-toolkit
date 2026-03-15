#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════╗
║  JobHunter — Freelance Job Search Scraper                    ║
║  Find remote freelance opportunities from multiple sources   ║
║  Author: Andika Zulist                                       ║
║  Version: 1.0.0                                              ║
╚═══════════════════════════════════════════════════════════════╝

Features:
  • Search freelance jobs from RemoteOK API
  • Scrape Hacker News "Who is Hiring?" threads 
  • Filter by keywords, salary range, tags
  • Export to CSV/JSON
  • Beautiful terminal output with colors
  
Usage:
  python job_scraper.py --search "python"
  python job_scraper.py --search "web scraping" --source remoteok
  python job_scraper.py --search "automation" --min-salary 50000
  python job_scraper.py --trending
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional

try:
    import requests
except ImportError:
    print("\n⚠️  Missing dependency. Install with:")
    print("   pip install requests\n")
    sys.exit(1)


# ============================================================
#  Colors & Formatting
# ============================================================

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RESET = '\033[0m'


def colorize(text, color):
    return f"{color}{text}{Colors.RESET}"


# ============================================================
#  Data Models
# ============================================================

@dataclass
class Job:
    """Represents a freelance job listing."""
    title: str
    company: str
    location: str = "Remote"
    salary: str = ""
    salary_min: int = 0
    salary_max: int = 0
    tags: list = field(default_factory=list)
    url: str = ""
    source: str = ""
    description: str = ""
    posted_at: str = ""
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())


# ============================================================
#  RemoteOK API Scraper
# ============================================================

class RemoteOKScraper:
    """
    Scrape job listings from RemoteOK's public API.
    RemoteOK provides a free JSON API at /api endpoint.
    """
    
    API_URL = "https://remoteok.com/api"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "JobHunter/1.0 (Portfolio Project by Andika Zulist)",
            "Accept": "application/json",
        })
    
    def fetch_jobs(self, limit: int = 100) -> list[Job]:
        """Fetch latest jobs from RemoteOK API."""
        print(f"  {colorize('🌐', Colors.CYAN)} Fetching from RemoteOK API...")
        
        try:
            response = self.session.get(self.API_URL, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            # First item is metadata, skip it
            raw_jobs = data[1:limit + 1] if len(data) > 1 else []
            
            jobs = []
            for raw in raw_jobs:
                try:
                    # Parse salary
                    salary_min = int(raw.get("salary_min", 0) or 0)
                    salary_max = int(raw.get("salary_max", 0) or 0)
                    salary_str = ""
                    if salary_min and salary_max:
                        salary_str = f"${salary_min:,} - ${salary_max:,}"
                    elif salary_min:
                        salary_str = f"${salary_min:,}+"
                    
                    # Parse date
                    posted = raw.get("date", "")
                    if posted:
                        try:
                            dt = datetime.fromisoformat(posted.replace("Z", "+00:00"))
                            posted = dt.strftime("%Y-%m-%d")
                        except (ValueError, TypeError):
                            pass
                    
                    job = Job(
                        title=raw.get("position", "Unknown"),
                        company=raw.get("company", "Unknown"),
                        location=raw.get("location", "Remote"),
                        salary=salary_str,
                        salary_min=salary_min,
                        salary_max=salary_max,
                        tags=raw.get("tags", []),
                        url=f"https://remoteok.com/remote-jobs/{raw.get('slug', '')}",
                        source="RemoteOK",
                        description=self._clean_html(raw.get("description", "")),
                        posted_at=posted,
                    )
                    jobs.append(job)
                except Exception:
                    continue
            
            print(f"  {colorize('✅', Colors.GREEN)} Fetched {len(jobs)} jobs from RemoteOK")
            return jobs
            
        except requests.exceptions.RequestException as e:
            print(f"  {colorize('❌', Colors.RED)} Failed to fetch RemoteOK: {e}")
            return []
    
    @staticmethod
    def _clean_html(text: str) -> str:
        """Remove HTML tags from text."""
        clean = re.sub(r'<[^>]+>', ' ', text)
        clean = re.sub(r'\s+', ' ', clean).strip()
        return clean[:300] if clean else ""


# ============================================================
#  Hacker News "Who is Hiring?" Scraper
# ============================================================

class HackerNewsScraper:
    """
    Scrape job listings from Hacker News "Who is Hiring?" threads.
    Uses the official HN API (free, no auth needed).
    """
    
    HN_API = "https://hacker-news.firebaseio.com/v0"
    
    def __init__(self):
        self.session = requests.Session()
    
    def _find_hiring_thread(self) -> Optional[int]:
        """Find the latest 'Who is Hiring?' thread."""
        print(f"  {colorize('🔍', Colors.CYAN)} Searching for latest 'Who is Hiring?' thread...")
        
        try:
            # Search HN user 'whoishiring' for their submissions
            response = self.session.get(
                f"{self.HN_API}/user/whoishiring.json",
                timeout=10
            )
            response.raise_for_status()
            user_data = response.json()
            
            # Get the latest submissions
            submitted = user_data.get("submitted", [])[:10]
            
            for item_id in submitted:
                try:
                    item = self.session.get(
                        f"{self.HN_API}/item/{item_id}.json",
                        timeout=10
                    ).json()
                    
                    title = item.get("title", "")
                    if "who is hiring" in title.lower():
                        print(f"  {colorize('✅', Colors.GREEN)} Found: {title}")
                        return item_id
                except Exception:
                    continue
                    
        except requests.exceptions.RequestException as e:
            print(f"  {colorize('❌', Colors.RED)} Failed to search HN: {e}")
        
        return None
    
    def fetch_jobs(self, max_comments: int = 50) -> list[Job]:
        """Fetch jobs from the latest 'Who is Hiring?' thread."""
        thread_id = self._find_hiring_thread()
        if not thread_id:
            print(f"  {colorize('⚠️', Colors.YELLOW)} Could not find hiring thread")
            return []
        
        try:
            # Get thread details
            thread = self.session.get(
                f"{self.HN_API}/item/{thread_id}.json",
                timeout=10
            ).json()
            
            kids = thread.get("kids", [])[:max_comments]
            jobs = []
            
            print(f"  {colorize('📖', Colors.CYAN)} Reading {len(kids)} job postings...")
            
            for i, comment_id in enumerate(kids):
                try:
                    if i > 0 and i % 10 == 0:
                        progress = "█" * (i // 5) + "░" * ((len(kids) - i) // 5)
                        print(f"\r  [{progress}] {i}/{len(kids)}", end="", flush=True)
                    
                    comment = self.session.get(
                        f"{self.HN_API}/item/{comment_id}.json",
                        timeout=10
                    ).json()
                    
                    text = comment.get("text", "")
                    if not text or comment.get("deleted"):
                        continue
                    
                    # Parse the job posting
                    job = self._parse_hn_job(text, comment_id)
                    if job:
                        jobs.append(job)
                    
                    # Rate limit
                    time.sleep(0.1)
                    
                except Exception:
                    continue
            
            print(f"\n  {colorize('✅', Colors.GREEN)} Found {len(jobs)} job postings from HN")
            return jobs
            
        except requests.exceptions.RequestException as e:
            print(f"  {colorize('❌', Colors.RED)} Failed to fetch HN thread: {e}")
            return []
    
    def _parse_hn_job(self, text: str, comment_id: int) -> Optional[Job]:
        """Parse a HN job posting comment into a Job object."""
        clean_text = re.sub(r'<[^>]+>', '\n', text)
        clean_text = re.sub(r'&[a-zA-Z]+;', ' ', clean_text)
        lines = [l.strip() for l in clean_text.split('\n') if l.strip()]
        
        if not lines:
            return None
        
        # First line usually contains company and title
        first_line = lines[0]
        
        # Try to extract company | title | location pattern
        parts = re.split(r'\s*[|]\s*', first_line)
        
        company = parts[0].strip() if len(parts) > 0 else "Unknown"
        title = parts[1].strip() if len(parts) > 1 else first_line[:80]
        location = parts[2].strip() if len(parts) > 2 else "Remote"
        
        # Look for salary hints
        salary = ""
        salary_min = 0
        salary_max = 0
        salary_match = re.search(r'\$[\d,]+(?:k)?(?:\s*-\s*\$?[\d,]+(?:k)?)?', clean_text, re.IGNORECASE)
        if salary_match:
            salary = salary_match.group()
        
        # Extract tags from common keywords
        tag_keywords = [
            "python", "javascript", "typescript", "react", "node", "go", "rust",
            "java", "ruby", "php", "aws", "docker", "kubernetes", "remote",
            "full-time", "part-time", "contract", "freelance", "data", "ml", "ai",
            "web scraping", "automation", "backend", "frontend", "fullstack",
        ]
        found_tags = []
        text_lower = clean_text.lower()
        for tag in tag_keywords:
            if tag in text_lower:
                found_tags.append(tag)
        
        description = ' '.join(lines[1:4]) if len(lines) > 1 else ""
        description = description[:300]
        
        return Job(
            title=title[:100],
            company=company[:80],
            location=location[:50],
            salary=salary,
            salary_min=salary_min,
            salary_max=salary_max,
            tags=found_tags[:10],
            url=f"https://news.ycombinator.com/item?id={comment_id}",
            source="HackerNews",
            description=description,
            posted_at="",
        )


# ============================================================
#  Job Search Engine
# ============================================================

class JobSearch:
    """Unified job search across all sources."""
    
    def __init__(self):
        self.remoteok = RemoteOKScraper()
        self.hackernews = HackerNewsScraper()
    
    def search(
        self,
        keywords: list[str] = None,
        source: str = "all",
        min_salary: int = 0,
        max_results: int = 50,
    ) -> list[Job]:
        """
        Search for jobs across all sources.
        
        Args:
            keywords: Search keywords to match
            source: remoteok, hackernews, or all
            min_salary: Minimum salary filter
            max_results: Maximum results to return
        """
        all_jobs = []
        
        print(f"\n  {colorize('🔎 Job Search', Colors.BOLD + Colors.CYAN)}")
        print(f"  {'━' * 50}")
        if keywords:
            print(f"  Keywords: {colorize(', '.join(keywords), Colors.YELLOW)}")
        if min_salary:
            print(f"  Min Salary: {colorize(f'${min_salary:,}', Colors.GREEN)}")
        print(f"  Sources: {colorize(source.upper(), Colors.BLUE)}")
        print(f"  {'━' * 50}\n")
        
        # Fetch from sources
        if source in ("remoteok", "all"):
            all_jobs.extend(self.remoteok.fetch_jobs(limit=200))
        
        if source in ("hackernews", "all"):
            all_jobs.extend(self.hackernews.fetch_jobs(max_comments=80))
        
        # Filter by keywords
        if keywords:
            filtered = []
            for job in all_jobs:
                searchable = f"{job.title} {job.company} {' '.join(job.tags)} {job.description}".lower()
                if any(kw.lower() in searchable for kw in keywords):
                    filtered.append(job)
            all_jobs = filtered
        
        # Filter by salary
        if min_salary > 0:
            all_jobs = [j for j in all_jobs if j.salary_min >= min_salary or j.salary_max >= min_salary]
        
        # Limit results
        all_jobs = all_jobs[:max_results]
        
        return all_jobs


# ============================================================
#  Display Functions
# ============================================================

def print_banner():
    """Print the app banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🎯  JobHunter v1.0                                     ║
║   ─────────────────────────                               ║
║   Freelance Job Search Scraper                            ║
║   Find remote opportunities from multiple sources         ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """
    print(colorize(banner, Colors.CYAN))


def display_jobs(jobs: list[Job]):
    """Display jobs in a formatted table."""
    if not jobs:
        print(f"\n  {colorize('😕 No jobs found matching your criteria.', Colors.YELLOW)}")
        print(f"  Try broader keywords or different sources.\n")
        return
    
    print(f"\n  {colorize(f'📋 Found {len(jobs)} matching jobs:', Colors.BOLD + Colors.GREEN)}")
    print(f"  {'━' * 90}")
    print(f"  {'#':<4} {'Title':<35} {'Company':<20} {'Salary':<18} {'Source':<12}")
    print(f"  {'─' * 4} {'─' * 35} {'─' * 20} {'─' * 18} {'─' * 12}")
    
    for i, job in enumerate(jobs, 1):
        title = job.title[:32] + "..." if len(job.title) > 35 else job.title
        company = job.company[:17] + "..." if len(job.company) > 20 else job.company
        salary = job.salary[:16] if job.salary else colorize("—", Colors.DIM)
        source_color = Colors.BLUE if job.source == "RemoteOK" else Colors.YELLOW
        source = colorize(job.source, source_color)
        
        print(f"  {i:<4} {title:<35} {company:<20} {salary:<18} {source}")
    
    print(f"  {'━' * 90}")
    
    # Stats
    with_salary = sum(1 for j in jobs if j.salary)
    sources = set(j.source for j in jobs)
    top_tags = {}
    for job in jobs:
        for tag in job.tags:
            top_tags[tag] = top_tags.get(tag, 0) + 1
    
    sorted_tags = sorted(top_tags.items(), key=lambda x: x[1], reverse=True)[:8]
    
    print(f"\n  {colorize('📊 Search Stats:', Colors.BOLD)}")
    print(f"  • Total found: {colorize(str(len(jobs)), Colors.GREEN)}")
    print(f"  • With salary: {colorize(str(with_salary), Colors.GREEN)}")
    print(f"  • Sources: {', '.join(colorize(s, Colors.BLUE) for s in sources)}")
    if sorted_tags:
        tags_str = ", ".join(f"{tag}({count})" for tag, count in sorted_tags)
        print(f"  • Top tags: {colorize(tags_str, Colors.CYAN)}")
    print()


def display_job_detail(job: Job, index: int):
    """Display detailed job information."""
    print(f"\n  {'═' * 60}")
    print(f"  {colorize(f'Job #{index}', Colors.BOLD)}")
    print(f"  {'═' * 60}")
    print(f"  📌 Title:    {colorize(job.title, Colors.BOLD)}")
    print(f"  🏢 Company:  {job.company}")
    print(f"  📍 Location: {job.location}")
    if job.salary:
        print(f"  💰 Salary:   {colorize(job.salary, Colors.GREEN)}")
    if job.tags:
        print(f"  🏷️  Tags:     {', '.join(colorize(t, Colors.CYAN) for t in job.tags)}")
    if job.posted_at:
        print(f"  📅 Posted:   {job.posted_at}")
    print(f"  🔗 URL:      {colorize(job.url, Colors.BLUE)}")
    print(f"  🌐 Source:   {job.source}")
    if job.description:
        print(f"  📝 Description:")
        # Word wrap description
        words = job.description.split()
        line = "     "
        for word in words:
            if len(line) + len(word) + 1 > 70:
                print(line)
                line = "     " + word
            else:
                line += " " + word
        if line.strip():
            print(line)
    print(f"  {'═' * 60}\n")


# ============================================================
#  Export Functions
# ============================================================

class JobExporter:
    """Export job search results."""
    
    @staticmethod
    def to_csv(jobs: list[Job], filename: str) -> str:
        """Export to CSV."""
        filepath = os.path.abspath(filename)
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            fieldnames = [
                "title", "company", "location", "salary",
                "salary_min", "salary_max", "tags", "url",
                "source", "description", "posted_at", "scraped_at"
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for job in jobs:
                row = asdict(job)
                row["tags"] = ", ".join(row["tags"])
                writer.writerow(row)
        
        print(f"  {colorize('💾', Colors.GREEN)} Saved to CSV: {colorize(filepath, Colors.YELLOW)}")
        return filepath
    
    @staticmethod
    def to_json(jobs: list[Job], filename: str) -> str:
        """Export to JSON."""
        filepath = os.path.abspath(filename)
        
        data = {
            "metadata": {
                "total_jobs": len(jobs),
                "sources": list(set(j.source for j in jobs)),
                "exported_at": datetime.now().isoformat(),
            },
            "jobs": [asdict(j) for j in jobs],
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"  {colorize('💾', Colors.GREEN)} Saved to JSON: {colorize(filepath, Colors.YELLOW)}")
        return filepath
    
    @staticmethod
    def print_summary(jobs: list[Job]):
        """Print a summary report."""
        if not jobs:
            return
        
        print(f"\n  {colorize('═' * 50, Colors.CYAN)}")
        print(f"  {colorize('📊 JOB SEARCH REPORT', Colors.BOLD + Colors.CYAN)}")
        print(f"  {colorize('═' * 50, Colors.CYAN)}")
        
        # By source
        sources = {}
        for j in jobs:
            sources[j.source] = sources.get(j.source, 0) + 1
        
        print(f"\n  {colorize('By Source:', Colors.BOLD)}")
        for source, count in sources.items():
            bar = "█" * count + "░" * (max(sources.values()) - count)
            print(f"  {source:<15} [{bar}] {count}")
        
        # By top tags
        tags = {}
        for j in jobs:
            for tag in j.tags:
                tags[tag] = tags.get(tag, 0) + 1
        
        if tags:
            top = sorted(tags.items(), key=lambda x: x[1], reverse=True)[:10]
            print(f"\n  {colorize('Top Skills in Demand:', Colors.BOLD)}")
            max_count = top[0][1] if top else 1
            for tag, count in top:
                bar_len = int(count / max_count * 20)
                bar = colorize("█" * bar_len, Colors.GREEN) + "░" * (20 - bar_len)
                print(f"  {tag:<15} [{bar}] {count}")
        
        # Salary stats
        salaries_min = [j.salary_min for j in jobs if j.salary_min > 0]
        salaries_max = [j.salary_max for j in jobs if j.salary_max > 0]
        
        if salaries_min:
            avg_min = sum(salaries_min) // len(salaries_min)
            avg_max = sum(salaries_max) // len(salaries_max) if salaries_max else avg_min
            print(f"\n  {colorize('Salary Insights:', Colors.BOLD)}")
            print(f"  • Jobs with salary: {len(salaries_min)} of {len(jobs)}")
            print(f"  • Average range: {colorize(f'${avg_min:,} - ${avg_max:,}', Colors.GREEN)}")
            if salaries_max:
                print(f"  • Highest: {colorize(f'${max(salaries_max):,}', Colors.GREEN)}")
        
        print(f"\n  {colorize('═' * 50, Colors.CYAN)}\n")


# ============================================================
#  CLI Interface
# ============================================================

def parse_args():
    parser = argparse.ArgumentParser(
        description="🎯 JobHunter — Freelance Job Search Scraper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python job_scraper.py --search "python"
  python job_scraper.py --search "web scraping" "automation"
  python job_scraper.py --search "python" --source remoteok --min-salary 80000
  python job_scraper.py --trending
  python job_scraper.py --search "react" --format json --output react_jobs
        """,
    )
    
    parser.add_argument(
        "--search", nargs="+", help="Keywords to search for"
    )
    parser.add_argument(
        "--trending", action="store_true",
        help="Show trending/latest jobs (no filter)"
    )
    parser.add_argument(
        "--source", type=str, default="remoteok",
        choices=["remoteok", "hackernews", "all"],
        help="Source to search (default: remoteok)"
    )
    parser.add_argument(
        "--min-salary", type=int, default=0,
        help="Minimum salary filter"
    )
    parser.add_argument(
        "--max-results", type=int, default=30,
        help="Maximum results to show (default: 30)"
    )
    parser.add_argument(
        "--output", "-o", type=str, default="jobs",
        help="Output filename (without extension)"
    )
    parser.add_argument(
        "--format", "-f", type=str, default="csv",
        choices=["csv", "json", "both"],
        help="Output format (default: csv)"
    )
    parser.add_argument(
        "--detail", type=int, default=0,
        help="Show detailed view for top N jobs"
    )
    
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()
    print_banner()
    
    # Determine search mode
    keywords = args.search
    if not keywords and not args.trending:
        print(f"  {colorize('❌', Colors.RED)} Please provide --search keywords or use --trending")
        print(f"  Run with --help for usage information\n")
        sys.exit(1)
    
    # Initialize search
    search = JobSearch()
    
    # Execute search
    jobs = search.search(
        keywords=keywords,
        source=args.source,
        min_salary=args.min_salary,
        max_results=args.max_results,
    )
    
    # Display results
    display_jobs(jobs)
    
    # Show detailed view for top N
    if args.detail > 0:
        for i, job in enumerate(jobs[:args.detail], 1):
            display_job_detail(job, i)
    
    # Print summary report
    if jobs:
        JobExporter.print_summary(jobs)
    
    # Export
    if jobs:
        exporter = JobExporter()
        
        if args.format in ("csv", "both"):
            exporter.to_csv(jobs, f"{args.output}.csv")
        
        if args.format in ("json", "both"):
            exporter.to_json(jobs, f"{args.output}.json")
    
    print(f"  {colorize('🎉 Done!', Colors.GREEN + Colors.BOLD)} ", end="")
    if jobs:
        print(f"Found {len(jobs)} matching jobs. Good luck with your search! 🚀\n")
    else:
        print(f"No matches found. Try different keywords.\n")


if __name__ == "__main__":
    main()
