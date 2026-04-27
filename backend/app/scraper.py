import selenium.webdriver as webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium_stealth import stealth
import time
import logging
import urllib.parse
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def scrape_google_maps_menu(restaurant_name: str) -> dict:
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-extensions')
    options.add_argument('--lang=en-US')
    options.add_argument('--window-size=1920,1080')
    options.add_experimental_option('prefs', {'intl.accept_languages': 'en,en-US'})
    
    driver = None
    try:
        logger.info(f"Starting advanced scraper for {restaurant_name}")
        
        driver = webdriver.Chrome(options=options)
        
        stealth(driver,
            languages=['en-US', 'en'],
            vendor='Google Inc.',
            platform='Win32',
            webgl_vendor='Intel Inc.',
            renderer='Intel Iris OpenGL Engine',
            fix_hairline=True,
        )
        
        # Build the target URL
        if restaurant_name.startswith("http"):
            target_url = restaurant_name
            if "hl=en" not in target_url:
                separator = "&" if "?" in target_url else "?"
                target_url += f"{separator}hl=en"
        else:
            query = urllib.parse.quote(restaurant_name)
            target_url = f"https://www.google.com/maps/search/{query}?hl=en"
            
        logger.info(f"Navigating to {target_url}")
        driver.get(target_url)
        
        # Wait for page to load
        time.sleep(10)
        
        # Try to find and click the 'Menu' tab
        menu_clicked = False
        menu_selectors = [
            "//button[contains(@aria-label, 'Menu')]",
            "//div[@role='tab'][contains(., 'Menu')]",
            "//button[contains(., 'Menu')]",
            "//span[contains(text(), 'Menu')]/ancestor::button",
            "//a[contains(@aria-label, 'Menu')]"
        ]
        
        for selector in menu_selectors:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for el in elements:
                    if el.is_displayed():
                        logger.info(f"Found Menu element with selector: {selector}")
                        driver.execute_script("arguments[0].scrollIntoView();", el)
                        time.sleep(1)
                        driver.execute_script("arguments[0].click();", el)
                        menu_clicked = True
                        break
                if menu_clicked: break
            except:
                continue
        
        # If no explicit menu tab, try to find "View Menu" links or buttons
        if not menu_clicked:
            try:
                # Search for any button that looks like a menu
                btns = driver.find_elements(By.TAG_NAME, "button")
                for btn in btns:
                    if "menu" in btn.text.lower() or "menu" in btn.get_attribute("aria-label").lower():
                        driver.execute_script("arguments[0].click();", btn)
                        menu_clicked = True
                        break
            except:
                pass

        time.sleep(5)
        
        # SCROLLING: Try to find the scrollable container for the menu
        logger.info("Scrolling to load menu subsections...")
        try:
            # The menu is often in a specific div that becomes scrollable
            scroll_containers = driver.find_elements(By.CSS_SELECTOR, "div.m6QErb.DxyBCb.kA9KIf.dS8AEf, div[role='main'], div.m6QErb")
            for container in scroll_containers:
                if container.is_displayed():
                    for _ in range(8): # Scroll more times to ensure subsections load
                        driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", container)
                        time.sleep(1.5)
                    break
        except Exception as e:
            logger.warning(f"Scroll failed: {e}")

        # EXTRACTION: Use a very robust JS script to find sections and items
        # It looks for sections (headers) and then items (name + price + desc)
        extracted_results = driver.execute_script("""
            const menu = [];
            let currentSection = "General";
            
            // Get all elements in the main pane
            const allElements = document.querySelectorAll('div[role="main"] *');
            
            allElements.forEach(el => {
                const text = el.innerText ? el.innerText.trim() : "";
                if (!text || text.length > 500) return;
                
                // Identify Section Headers: 
                // Usually have classes like 'fontHeadlineSmall' or 'fontTitleLarge'
                // and are NOT part of a listitem
                const isHeader = (el.classList.contains('fontTitleLarge') || 
                                 (el.classList.contains('fontHeadlineSmall') && !el.closest('[role="listitem"]'))) &&
                                 text.length < 50 && !/\\d/.test(text); // No numbers in headers usually
                
                if (isHeader) {
                    currentSection = text;
                }
                
                // Identify Menu Items:
                // Look for items with role='listitem' or specific containers
                if (el.getAttribute('role') === 'listitem' || el.classList.contains('m6QErb') && el.querySelector('div.fontHeadlineSmall')) {
                    const nameEl = el.querySelector('div.fontHeadlineSmall');
                    const priceEl = el.querySelector('div.fontTitleSmall, span[aria-label*="price"], div.fontBodyMedium:last-child');
                    
                    if (nameEl && nameEl.innerText.trim()) {
                        const name = nameEl.innerText.trim();
                        // Only add if not already added
                        if (!menu.find(m => m.name === name && m.section === currentSection)) {
                            const price = priceEl ? priceEl.innerText.trim() : "N/A";
                            const description = el.innerText.replace(name, '').replace(price, '').trim().substring(0, 150);
                            
                            menu.push({
                                section: currentSection,
                                name: name,
                                price: price,
                                description: description
                            });
                        }
                    }
                }
            });
            return menu;
        """)

        # Format the output for the user to see immediately
        if extracted_results:
            formatted_text = "--- STRUCTURED MENU ---\n\n"
            current_sec = ""
            for item in extracted_results:
                if item['section'] != current_sec:
                    current_sec = item['section']
                    formatted_text += f"\n[{current_sec}]\n" + "="*len(current_sec) + "\n"
                formatted_text += f"• {item['name']} - {item['price']}\n  {item['description']}\n"
        else:
            formatted_text = "No structured menu items found. Fallback to raw text extraction.\n\n"
            try:
                formatted_text += driver.find_element(By.CSS_SELECTOR, "div[role='main']").text
            except:
                formatted_text += driver.find_element(By.TAG_NAME, "body").text

        return {
            "restaurant_name": restaurant_name,
            "status": "success",
            "structured_menu": extracted_results,
            "extracted_data": formatted_text[:20000] # Full list
        }
        
    except Exception as e:
        logger.error(f"Error scraping {restaurant_name}: {e}")
        return {
            "restaurant_name": restaurant_name,
            "error": str(e),
            "status": "error"
        }
    finally:
        if driver:
            driver.quit()
