"""
Dice job scraper using Selenium (Tech-focused jobs)
"""
from typing import List, Dict
from urllib.parse import urlencode
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
from .selenium_base import SeleniumBaseScraper


class DiceScraperSelenium(SeleniumBaseScraper):
    def __init__(self, headless: bool = True):
        super().__init__("dice", headless)
        self.base_url = "https://www.dice.com"
    
    def build_search_url(self, search_query: Dict) -> str:
        """Build Dice search URL"""
        params = {
            'q': search_query['keywords'],
            'location': search_query.get('location', ''),
            'filters.postedDate': 'ONE',  # Last 24 hours
        }
        return f"{self.base_url}/jobs?{urlencode(params)}"
    
    def scrape(self, search_query: Dict) -> List[Dict]:
        """Scrape jobs from Dice using Selenium"""
        jobs = []
        url = self.build_search_url(search_query)
        
        print(f"[Dice] Scraping: {url}")
        
        try:
            # Navigate to the page
            self.navigate_to(url)
            
            # Wait for job cards to load
            self.wait_for_element(By.CSS_SELECTOR, 'div[data-cy="card"], div.card', timeout=10)
            
            # Scroll to load more jobs
            self.scroll_slowly()
            
            # Small delay
            self.human_like_delay(1, 2)
            
            # Get page source and parse
            page_source = self.get_page_source()
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Find job cards
            job_cards = soup.find_all('div', {'data-cy': 'card'})
            if not job_cards:
                job_cards = soup.find_all('div', class_='card')
            
            print(f"[Dice] Found {len(job_cards)} job cards")
            
            for card in job_cards[:50]:
                try:
                    # Extract title
                    title_elem = card.find('a', {'data-cy': 'card-title-link'})
                    if not title_elem:
                        title_elem = card.find('a', class_='card-title-link')
                    if not title_elem:
                        continue
                    
                    title = self.clean_text(title_elem.get_text())
                    
                    # Get job URL
                    href = title_elem.get('href', '')
                    if href.startswith('/'):
                        job_url = self.base_url + href
                    elif not href.startswith('http'):
                        job_url = self.base_url + '/' + href
                    else:
                        job_url = href
                    
                    # Extract company
                    company_elem = card.find('a', {'data-cy': 'card-company'})
                    if not company_elem:
                        company_elem = card.find('a', class_='card-company')
                    company = self.clean_text(company_elem.get_text()) if company_elem else "Unknown"
                    
                    # Extract location
                    location_elem = card.find('span', {'data-cy': 'card-location'})
                    if not location_elem:
                        location_elem = card.find('span', class_='card-location')
                    location = self.clean_text(location_elem.get_text()) if location_elem else ""
                    
                    # Check for promoted
                    is_promoted = (
                        card.find('span', string=lambda s: s and 'featured' in s.lower()) is not None or
                        'featured' in card.get('class', [])
                    )
                    
                    # Extract description
                    desc_elem = card.find('div', {'data-cy': 'card-summary'})
                    if not desc_elem:
                        desc_elem = card.find('div', class_='card-description')
                    description = self.clean_text(desc_elem.get_text()) if desc_elem else ""
                    
                    # Extract skills/tags
                    skills_elem = card.find('div', {'data-cy': 'skill-badges'})
                    skills = []
                    if skills_elem:
                        skill_tags = skills_elem.find_all('span')
                        skills = [self.clean_text(tag.get_text()) for tag in skill_tags]
                    
                    job_data = {
                        'job_id': self.generate_job_id(job_url, title, company),
                        'portal': self.portal_name,
                        'title': title,
                        'company': company,
                        'location': location,
                        'description': description,
                        'url': job_url,
                        'posted_date': None,  # Dice doesn't always show dates clearly
                        'salary': '',
                        'is_promoted': is_promoted,
                        'is_sponsored': is_promoted,
                        'is_reposted': False,
                        'keywords': search_query['keywords'].split() + skills[:5],
                        'raw_data': {'skills': skills}
                    }
                    
                    if not self.is_promoted(card, job_data):
                        jobs.append(job_data)
                    else:
                        print(f"[Dice] Filtered promoted: {title}")
                    
                except Exception as e:
                    print(f"[Dice] Error parsing job card: {e}")
                    continue
            
            print(f"[Dice] Successfully extracted {len(jobs)} jobs")
            
        except Exception as e:
            print(f"[Dice] Error during scraping: {e}")
        
        return jobs
