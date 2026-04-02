# Selenium Web Scraper with `uv`

A professional, CLI-based web scraper built with Python 3.10+, Selenium, and `uv`.

## 🚀 Quick Start

Ensure you have [uv](https://astral.sh/uv/) installed.

### 1. Initialize and Install

```bash
uv init --name selenium-scraper
uv add selenium webdriver-manager
```

### 2. Run the Crawler

```bash
uv run main.py --url https://jb-connect.com/ --output scrape-jbc.txt
```

- `--url`: The starting point for the crawl (e.g., `https://jb-connect.com/`).
- `--output`: Specify the filename for saved text data (e.g., `scrape-jbc.txt`).
- `--max_pages`: Limit the number of pages to visit (default: 50).

## 🔧 Features

- **Full-Site Crawling**: Automatically discovers and visits all internal links.
- **Text Export**: Saves formatted text data (Titles and Content) to a `.txt` file.
- **Anti-Detection**: Implements CDP commands and custom headers to bypass modern web blocks.
- **`uv` Powered**: Fast, deterministic dependency management.

## 📄 Documentation

For a detailed guide on how to build and extend this scraper, see [scraping_guideline.md](scraping_guideline.md).
