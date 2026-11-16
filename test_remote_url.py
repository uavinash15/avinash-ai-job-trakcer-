import time
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from scrapers.selenium_base import SeleniumBaseScraper
from bs4 import BeautifulSoup

def main():
    scraper = SeleniumBaseScraper("debug_remote", headless=True)
    try:
        url = "https://www.naukri.com/remote-software-engineer-jobs"
        print(f"[Test] Navigating to: {url}")
        scraper.navigate_to(url)
        time.sleep(10)
        page_source = scraper.get_page_source()
        soup = BeautifulSoup(page_source, "html.parser")
        found = soup.select("div.srp-jobtuple-wrapper")
        print(f"[Test] Found srp-jobtuple-wrapper elements: {len(found)}")
        title_tag = soup.find("title")
        title_text = title_tag.get_text(strip=True) if title_tag else "No title"
        print(f"[Test] Page Title: {title_text}")
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
