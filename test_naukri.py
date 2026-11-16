import sys
import os

# Ensure project root is in PYTHONPATH
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from scrapers.naukri_scraper_selenium import NaukriScraperSelenium
import config


def main():
    # Example search query for Indian jobs only
    search_query = {
        'keywords': 'software engineer',
        'location': 'Bangalore',
    }
    # Enable India-only filter if not already set
    config.FILTER_INDIA_ONLY = True
    scraper = NaukriScraperSelenium(headless=True)
    jobs = scraper.scrape(search_query)
    print(f"Found {len(jobs)} jobs from Naukri")
    for job in jobs[:5]:
        print('---')
        print(f"Title: {job.get('title')}")
        print(f"Company: {job.get('company')}")
        print(f"Location: {job.get('location')}")
        print(f"URL: {job.get('url')}")
        print(f"Promoted: {job.get('is_promoted')}")
        print(f"Keywords: {job.get('keywords')}")

if __name__ == "__main__":
    main()
