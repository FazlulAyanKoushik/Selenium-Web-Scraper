from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
query = input("Enter the query: ")
driver.get(f"https://www.amazon.in/s?k={query}")

# 1. Wait for results to load and handle hierarchy variations
try:
    # Check for CAPTCHA first
    if "Enter the characters you see below" in driver.page_source:
        print("CAPTCHA detected. Amazon is blocking the automated request.")
    else:
        # List of selectors from most specific to most general
        selectors = [
            "div[data-component-type='s-search-result'] h2 a",
            "div[data-component-type='s-search-result'] a.a-link-normal.a-text-normal",
            ".s-result-item h2 a",
            "a.a-link-normal.a-text-normal"
        ]
        
        element = None
        for selector in selectors:
            try:
                # Shorter wait per selector to fail fast and try the next
                element = WebDriverWait(driver, 3).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                if element:
                    break
            except:
                continue

        if element:
            print("Link Found:", element.get_attribute("href"))
            
            # innerText is more reliable for nested structures like <a><h2><span>...
            text = element.get_attribute("innerText").strip()
            if not text:
                text = element.text.strip()
            
            print("Product Title:", text)
        else:
            print("Error: Could not locate the product element. Amazon's layout might have changed.")

except Exception as e:
    print(f"Error finding element: {e}")

time.sleep(5)
driver.quit()
