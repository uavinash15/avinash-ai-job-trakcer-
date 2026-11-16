#!/usr/bin/env python3
"""
Test script for fixed Glassdoor and ZipRecruiter scrapers
Tests the improved selectors and extraction logic
"""

from scrapers.glassdoor_scraper_selenium import GlassdoorScraperSelenium
from scrapers.ziprecruiter_scraper_selenium import ZipRecruiterScraperSelenium

def test_scraper(scraper, scraper_name, search_query):
    """Test a single scraper"""
    print(f"\n{'='*60}")
    print(f"Testing {scraper_name.upper()} Scraper")
    print('='*60)
    print(f"\nSearch: {search_query['keywords']} in {search_query['location']}")
    
    try:
        jobs = scraper.scrape(search_query)
        
        if jobs:
            print(f"✅ SUCCESS: Found {len(jobs)} jobs")
            print(f"\nSample jobs:")
            for i, job in enumerate(jobs[:3], 1):
                print(f"  {i}. {job['title']}")
                print(f"     Company: {job['company']}")
                print(f"     Location: {job['location']}")
                if job.get('salary'):
                    print(f"     Salary: {job['salary']}")
                print(f"     URL: {job['url'][:60]}...")
                print()
        else:
            print(f"⚠️  WARNING: No jobs found")
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        scraper.close()
        print("Closing browser...")

def main():
    """Run tests for both scrapers"""
    
    print("\n" + "="*70)
    print("  FIXED SCRAPERS TEST")
    print("  Testing: ZipRecruiter and Glassdoor")
    print("="*70)
    
    # Test query
    search_query = {
        'keywords': 'AI Engineer',
        'location': 'Remote'
    }
    
    # Test ZipRecruiter
    print("\n" + "="*70)
    print("TEST 1/2: ZipRecruiter (Fixed)")
    print("="*70)
    zip_scraper = ZipRecruiterScraperSelenium(headless=True)
    test_scraper(zip_scraper, "ZipRecruiter", search_query)
    
    # Test Glassdoor
    print("\n" + "="*70)
    print("TEST 2/2: Glassdoor (Fixed)")
    print("="*70)
    glass_scraper = GlassdoorScraperSelenium(headless=True)
    test_scraper(glass_scraper, "Glassdoor", search_query)
    
    print("\n" + "="*70)
    print("  TEST COMPLETE")
    print("="*70)
    print("\nIf both scrapers found jobs, run the full system:")
    print("  python main_selenium.py")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
