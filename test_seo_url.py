import time
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from scrapers.selenium_base import SeleniumBaseScraper
from bs4 import BeautifulSoup

def test_url(url, label):
    scraper = SeleniumBaseScraper("debug_seo", headless=True)
    try:
        print(f"\n[Test] Testing {label} URL: {url}")
        scraper.navigate_to(url)
        time.sleep(10)
        page_source = scraper.get_page_source()
        soup = BeautifulSoup(page_source, "html.parser")
        found = soup.select("div.srp-jobtuple-wrapper")
        print(f"[Test] Found srp-jobtuple-wrapper elements: {len(found)}")
        
        # Print a snippet of body text to check what page it is
        title_tag = soup.find("title")
        title_text = title_tag.get_text(strip=True) if title_tag else "No title"
        print(f"[Test] Page Title: {title_text}")
    finally:
        scraper.close()

def main():
    # Test 1: Keywords + Location
    test_url("https://www.naukri.com/software-engineer-jobs-in-bangalore", "Keywords + Location")
    
    # Test 2: Keywords only
    test_url("https://www.naukri.com/software-engineer-jobs", "Keywords only")

if __name__ == "__main__":
    main()
