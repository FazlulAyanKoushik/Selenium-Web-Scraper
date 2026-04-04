import argparse
import time
import random
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def get_driver():
    """Initializes and returns a Selenium driver with anti-detection flags."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Headless mode for crawling
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # Anti-detection flags
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    
    # Realistic User-Agent
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36")

    # Initialize WebDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Execute CDP command to remove the 'webdriver' property from navigator
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })
    
    return driver

class WebCrawler:
    def __init__(self, base_url, output_file="scrape-jbc.txt", max_pages=50):
        self.base_url = base_url
        self.domain = urlparse(base_url).netloc
        self.output_file = output_file
        self.max_pages = max_pages
        self.visited = set()
        self.queue = [base_url]
        self.driver = None

        # Clean the output file before starting
        with open(self.output_file, "w", encoding="utf-8") as f:
            f.write(f"--- Full Website Scraping: {base_url} ---\n")
            f.write(f"--- Started at: {time.strftime('%Y-%m-%d %H:%M:%S')} ---\n\n")

    def is_internal(self, url):
        """Checks if the URL belongs to the same domain."""
        return urlparse(url).netloc == self.domain

    def scrape_page(self, url):
        """Scrapes a single page and extracts text and internal links."""
        print(f"🚀 Scraping: {url}")
        
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Mimic human behavior
            time.sleep(random.uniform(1.5, 3.5))

            title = self.driver.title
            content_text = []

            # Extract header and paragraph text
            elements = self.driver.find_elements(By.CSS_SELECTOR, "h1, h2, h3, h4, p, li")
            for el in elements:
                text = el.text.strip()
                if text:
                    content_text.append(text)

            # Extract internal links for continued crawling
            links = []
            anchor_tags = self.driver.find_elements(By.TAG_NAME, "a")
            for a in anchor_tags:
                href = a.get_attribute("href")
                if href:
                    # Clean up the URL (remove fragments like #content)
                    clean_url = urljoin(url, href).split('#')[0].rstrip('/')
                    if self.is_internal(clean_url) and clean_url not in self.visited:
                        links.append(clean_url)

            # Append data to text file
            with open(self.output_file, "a", encoding="utf-8") as f:
                f.write(f"\nURL: {url}\n")
                f.write(f"TITLE: {title}\n")
                f.write("-" * 40 + "\n")
                f.write("\n".join(content_text) + "\n")
                f.write("=" * 60 + "\n")

            return list(set(links))

        except Exception as e:
            print(f"❌ Error scraping {url}: {str(e)}")
            return []

    def run(self):
        """Main loop for the crawler."""
        self.driver = get_driver()
        
        try:
            while self.queue and len(self.visited) < self.max_pages:
                url = self.queue.pop(0)
                if url in self.visited:
                    continue
                
                self.visited.add(url)
                new_links = self.scrape_page(url)
                
                # Add discovered links to the queue if they aren't visited
                for link in new_links:
                    if link not in self.visited and link not in self.queue:
                        self.queue.append(link)
                
                print(f"📊 Progress: {len(self.visited)} pages visited. {len(self.queue)} in queue.")

            print(f"\n🎉 Crawling complete! Total pages visited: {len(self.visited)}")
            print(f"📄 Data saved to {self.output_file}")

        finally:
            if self.driver:
                self.driver.quit()

def main():
    parser = argparse.ArgumentParser(description="A full-site Selenium-based web crawler with text export.")
    parser.add_argument("--url", type=str, required=True, help="The entry-point URL (e.g., https://jb-connect.com/)")
    parser.add_argument("--output", type=str, default="scrape-jbc.txt", help="Output text filename")
    parser.add_argument("--max_pages", type=int, default=50, help="Maximum number of pages to visit")
    
    args = parser.parse_args()
    
    crawler = WebCrawler(args.url, args.output, args.max_pages)
    crawler.run()

if __name__ == "__main__":
    main()
