"""
Job portal scrapers (Selenium-based)
"""
from .selenium_base import SeleniumBaseScraper
from .indeed_scraper_selenium import IndeedScraperSelenium
from .linkedin_scraper_selenium import LinkedInScraperSelenium
from .glassdoor_scraper_selenium import GlassdoorScraperSelenium
from .dice_scraper_selenium import DiceScraperSelenium
from .ziprecruiter_scraper_selenium import ZipRecruiterScraperSelenium
from .naukri_scraper_selenium import NaukriScraperSelenium

__all__ = [
    'SeleniumBaseScraper',
    'IndeedScraperSelenium',
    'LinkedInScraperSelenium',
    'GlassdoorScraperSelenium',
    'DiceScraperSelenium',
    'ZipRecruiterScraperSelenium',
    'NaukriScraperSelenium'
]
