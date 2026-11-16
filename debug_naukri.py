"""
Debug script: Open Naukri, wait for page to load, dump HTML to file
so we can identify correct CSS selectors.
"""
import time
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from scrapers.selenium_base import SeleniumBaseScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

URL = "https://www.naukri.com/software-engineer-jobs-in-bangalore"

scraper = SeleniumBaseScraper("debug", headless=False)

try:
    print(f"[Debug] Navigating to: {URL}")
    scraper.navigate_to(URL)

    # Wait up to 25 seconds for ANY article/div that looks like a job card
    print("[Debug] Waiting 25s for page to settle …")
    time.sleep(25)

    page_source = scraper.get_page_source()

    # Save full HTML
    html_path = os.path.join(os.path.dirname(__file__), "naukri_debug.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page_source)
    print(f"[Debug] Full HTML saved to: {html_path}")

    # Parse and look for anything that contains a job title link
    soup = BeautifulSoup(page_source, "html.parser")

    # Try a variety of known/guessed selectors and report counts
    selectors = [
        ("div.srp-jobtuple-wrapper", {}),
        ("div.jobTuple", {}),
        ("article.jobTupleHeader", {}),
        ("div.job-container", {}),
        ("div[class*='jobtuple']", {}),
        ("div[class*='job-tuple']", {}),
        ("div[class*='JobTuple']", {}),
        ("article", {}),
        ("div[data-job-id]", {}),
        ("div[class*='card']", {}),
        ("li[class*='job']", {}),
    ]

    print("\n[Debug] Selector probe results:")
    for sel, _ in selectors:
        found = soup.select(sel)
        print(f"  {sel!r:<45} → {len(found)} elements")

    # Print a snippet of body text to confirm page loaded
    body_text = soup.get_text(separator=" ", strip=True)[:500]
    print(f"\n[Debug] Body text snippet:\n{body_text}")

    # Print the first 3 <a> tags that might be job links
    print("\n[Debug] First 10 anchor texts:")
    for a in soup.find_all("a", href=True)[:10]:
        print(f"  text={a.get_text(strip=True)!r}  href={a['href'][:80]!r}")

finally:
    scraper.close()
    print("\n[Debug] Browser closed.")
