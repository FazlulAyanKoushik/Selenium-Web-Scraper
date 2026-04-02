# Dynamic Web Scraping with Selenium & `uv`

This guide provides a professional approach to scraping modern, dynamic websites using `uv` for dependency management.

---

## 1. Prerequisites

- **Python 3.10+**: Recommended for modern async support and performance.
- **Google Chrome**: Installed on your system.
- **`uv`**: Installed on your system (`brew install uv` or `curl -LsSf https://astral.sh/uv/install.sh | sh`).

---

## 2. Project Setup with `uv`

### Initialize Project

```bash
uv init --name selenium-scraper
```

### Add Dependencies
`uv` automatically creates and manages a virtual environment in `.venv/` when you add dependencies or run your project.

```bash
uv add selenium webdriver-manager
```

---

## 3. Core Selenium Concepts

### Initializing the Driver (Headless)

```python
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

# Setup Chrome Options
chrome_options = Options()
chrome_options.add_argument("--headless")  # Run without a GUI window
chrome_options.add_argument("--window-size=1920,1080")

# Initialize Driver
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)
```

### Handling Dynamic Content (Wait Tactics)

Dynamic sites often load data *after* the initial page load. Selenium provides two types of waits:

1. **Implicit Wait**: A global timeout for all element lookups.
   ```python
   driver.implicitly_wait(10) # Wait up to 10s for ANY element
   ```

2. **Explicit Wait (Recommended)**: Wait for a *specific* condition (e.g., an element being visible).
   ```python
   from selenium.webdriver.support.ui import WebDriverWait
   from selenium.webdriver.support import expected_conditions as EC
   from selenium.webdriver.common.by import By

   # Wait specifically for the 'team-member' class to appear
   wait = WebDriverWait(driver, 10)
   element = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "wp-block-column")))
   ```

---

## 4. Full-Site Crawling & Anti-Detection

Modern sites often block standard Selenium signatures. Use these techniques to avoid 403 Forbidden errors when crawling multiple pages.

### URL Discovery Logic
The crawler maintains a queue of URLs and a "visited" set to ensure each page is visited only once.

```python
# Discovered internal links are added to a queue
full_url = urljoin(base_url, href)
if urlparse(full_url).netloc == target_domain and full_url not in visited:
    queue.append(full_url)
```

### Bypassing Blocks
- **Navigator Property**: Use `execute_cdp_cmd` to remove the `webdriver` signature.
- **Headless Options**: Standardize headers to look like a real browser.

---

## 5. Running the Crawler

Use `uv run` to execute the full-site crawler.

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
 uses `uv.lock` to ensure the same dependency versions across environments.
3. **Environment Management**: It handles virtual environments automatically behind the scenes.
