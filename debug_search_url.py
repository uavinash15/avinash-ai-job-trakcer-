import time
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from scrapers.selenium_base import SeleniumBaseScraper
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup

URL = "https://www.naukri.com/jobsearch/result?k=software+engineer&l=Bangalore"

scraper = SeleniumBaseScraper("debug_search", headless=True)

try:
    print(f"[Debug] Navigating to: {URL}")
    scraper.navigate_to(URL)

    print("[Debug] Waiting 15s for page to load...")
    time.sleep(15)

    page_source = scraper.get_page_source()

    # Save full HTML
    html_path = os.path.join(os.path.dirname(__file__), "search_debug.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page_source)
    print(f"[Debug] Full HTML saved to: {html_path}")

    # Parse and look for job cards
    soup = BeautifulSoup(page_source, "html.parser")
    found = soup.select("div.srp-jobtuple-wrapper")
    print(f"[Debug] Found srp-jobtuple-wrapper elements: {len(found)}")
    
    # Check if there is a captcha or block text
    body_text = soup.get_text(separator=" ", strip=True)[:1000]
    print(f"[Debug] Body text snippet:\n{body_text}")

finally:
    scraper.close()
    print("[Debug] Browser closed.")
