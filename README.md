# 🧰 ScraperToolkit

**Professional Python web scraping toolkit — Product data extraction & freelance job search.**

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 🗂️ What's Inside

| Tool | Description |
|------|-------------|
| 🕷️ **ProductScraper Pro** | Scrape product data from e-commerce websites |
| 🎯 **JobHunter** | Search freelance jobs from RemoteOK & Hacker News |
| 🎮 **Interactive Demo** | Guided showcase of all capabilities |

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔄 **Smart Retry Logic** | Exponential backoff on failures |
| 🎭 **User-Agent Rotation** | Stealth mode with random browser headers |
| ⏱️ **Rate Limiting** | Configurable delay between requests |
| 📊 **Multiple Export Formats** | CSV, JSON |
| 🎨 **Rich Terminal Output** | Progress bars, colors & formatted tables |
| 🎯 **Job Search** | Keyword/salary filtering with skill demand analysis |

## 🚀 Quick Start

### Installation

```bash
pip install requests beautifulsoup4
```

### Run Interactive Demo

```bash
python demo.py
```

### ProductScraper Pro

```bash
# Run demo (scrapes books.toscrape.com)
python scraper.py --demo

# Scrape with pagination
python scraper.py --url "https://books.toscrape.com" --pages 5

# Export to JSON
python scraper.py --demo --format json --output my_products

# Export to both CSV and JSON
python scraper.py --demo --format both
```

### JobHunter — Freelance Job Search

```bash
# Search for Python jobs
python job_scraper.py --search "python"

# Search multiple keywords
python job_scraper.py --search "web scraping" "automation"

# Filter by minimum salary
python job_scraper.py --search "python" --min-salary 80000

# Search from all sources (RemoteOK + Hacker News)
python job_scraper.py --search "react" --source all

# Show latest trending jobs
python job_scraper.py --trending

# Export to JSON with detailed view
python job_scraper.py --search "python" --format json --detail 5
```

## 📋 CLI Options

### ProductScraper

| Option | Default | Description |
|--------|---------|-------------|
| `--url` | — | Target URL to scrape |
| `--demo` | — | Run demo (books.toscrape.com) |
| `--pages` | 3 | Max pages to scrape |
| `--output`, `-o` | `products` | Output filename |
| `--format`, `-f` | `csv` | csv, json, both |
| `--delay` | 1.0 | Delay between requests (sec) |

### JobHunter

| Option | Default | Description |
|--------|---------|-------------|
| `--search` | — | Keywords to search |
| `--trending` | — | Show latest jobs |
| `--source` | `remoteok` | remoteok, hackernews, all |
| `--min-salary` | 0 | Minimum salary filter |
| `--max-results` | 30 | Max results |
| `--output`, `-o` | `jobs` | Output filename |
| `--format`, `-f` | `csv` | csv, json, both |
| `--detail` | 0 | Show N detailed job views |

## 📦 Output Examples

### Product CSV
```csv
name,price,rating,availability,url,image_url,description,scraped_at
"A Light in the Attic",£51.77,Three,In stock,...,...,...,2026-03-05T...
```

### Job JSON
```json
{
  "metadata": {
    "total_jobs": 15,
    "sources": ["RemoteOK"],
    "exported_at": "2026-03-05T..."
  },
  "jobs": [
    {
      "title": "Senior Python Developer",
      "company": "TechCorp",
      "salary": "$120,000 - $160,000",
      "tags": ["python", "django", "aws"],
      "url": "https://remoteok.com/...",
      "source": "RemoteOK"
    }
  ]
}
```

## 🏗️ Architecture

```
python-scraper/
├── scraper.py          — ProductScraper Pro (e-commerce)
│   ├── Product         — Data model (dataclass)
│   ├── ProductScraper  — Core engine with retry/rotation
│   └── DataExporter    — CSV/JSON export
│
├── job_scraper.py      — JobHunter (freelance search)
│   ├── Job             — Job data model
│   ├── RemoteOKScraper — RemoteOK API integration
│   ├── HackerNewsScraper — HN hiring thread parser
│   ├── JobSearch       — Unified search with filters
│   └── JobExporter     — Results export + analytics
│
├── demo.py             — Interactive demo (menu-driven)
└── README.md           — This file
```

## ⚠️ Disclaimer

This toolkit is for educational & portfolio purposes. Always respect `robots.txt` and website terms of service. The job scraper uses public APIs (RemoteOK, HN Firebase API) that are designed for programmatic access.

## 📄 License

MIT License — free to use and modify.

## 👨‍💻 Author

**Andika Zulist** — Available for freelance web scraping & Python automation projects.
