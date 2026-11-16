"""
LinkedIn job scraper using Selenium
NOTE: LinkedIn has aggressive anti-bot protection. This may require login.
"""
from typing import List, Dict
from urllib.parse import urlencode
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from .selenium_base import SeleniumBaseScraper
import config


class LinkedInScraperSelenium(SeleniumBaseScraper):
    def __init__(self, headless: bool = True, email: str = None, password: str = None):
        super().__init__("linkedin", headless)
        self.base_url = "https://www.linkedin.com"
        self.email = email
        self.password = password
        self.logged_in = False
    
    def login(self):
        """Login to LinkedIn if credentials provided"""
        if not self.email or not self.password:
            print("[LinkedIn] No credentials provided - trying without login")
            return False
        
        try:
            print("[LinkedIn] Attempting to login...")
            self.driver.get("https://www.linkedin.com/login")
            self.human_like_delay(2, 3)
            
            # Enter email
            email_field = self.wait_for_element(By.ID, "username", timeout=10)
            if email_field:
                email_field.send_keys(self.email)
                self.human_like_delay(1, 2)
            
            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.password)
            self.human_like_delay(1, 2)
            
            # Click login
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            
            # Wait for navigation
            self.human_like_delay(3, 5)
            
            # Check if login successful
            if "feed" in self.driver.current_url or "linkedin.com/in" in self.driver.current_url:
                print("[LinkedIn] Login successful!")
                self.logged_in = True
                return True
            else:
                print("[LinkedIn] Login may have failed - continuing anyway")
                return False
                
        except Exception as e:
            print(f"[LinkedIn] Login error: {e}")
            print("[LinkedIn] Continuing without login...")
            return False
    
    def build_search_url(self, search_query: Dict) -> str:
        """Build LinkedIn search URL"""
        params = {
            'keywords': search_query['keywords'],
            'location': search_query.get('location', ''),
            'f_TPR': 'r86400',  # Last 24 hours
            'sortBy': 'DD',  # Sort by date
        }
        if search_query.get('job_type') == 'Part-time' or 'part time' in search_query['keywords'].lower():
            params['f_JT'] = 'P'
        return f"{self.base_url}/jobs/search/?{urlencode(params)}"
    
    def scrape(self, search_query: Dict) -> List[Dict]:
        """Scrape jobs from LinkedIn using Selenium"""
        jobs = []
        url = self.build_search_url(search_query)
        
        print(f"[LinkedIn] Scraping: {url}")
        
        try:
            # Skip login for now - LinkedIn aggressively blocks automated logins
            # Try to scrape public listings instead
            if self.email and self.password and not self.logged_in:
                print("[LinkedIn] Skipping login (LinkedIn blocks automated logins)")
                print("[LinkedIn] Attempting to scrape public job listings...")
            
            # Navigate to jobs page
            self.navigate_to(url)
            
            # Wait a bit for page to load
            self.human_like_delay(3, 5)
            
            # Scroll to load jobs - with error handling
            try:
                self.scroll_slowly()
                self.human_like_delay(2, 3)
            except Exception as scroll_error:
                print(f"[LinkedIn] Warning: Scrolling failed ({scroll_error}), continuing anyway...")
            
            # Get page source
            try:
                page_source = self.get_page_source()
            except Exception as e:
                print(f"[LinkedIn] Error getting page source: {e}")
                return jobs
            
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Find job cards - LinkedIn has multiple possible structures
            # Try multiple selectors
            job_cards = []
            
            # Try different selectors
            job_cards = soup.find_all('div', class_='base-card')
            if not job_cards:
                job_cards = soup.find_all('li', class_=lambda x: x and 'job' in str(x).lower())
            if not job_cards:
                job_cards = soup.find_all('div', {'data-job-id': True})
            if not job_cards:
                # Try finding by job link pattern - get parent containers
                job_links = soup.find_all('a', href=lambda x: x and '/jobs/view/' in x)
                if job_links:
                    # Get unique parent containers
                    parents = []
                    for link in job_links:
                        parent = link.find_parent('li') or link.find_parent('div', class_=lambda x: x and 'card' in str(x).lower())
                        if parent and parent not in parents:
                            parents.append(parent)
                    job_cards = parents
            
            print(f"[LinkedIn] Found {len(job_cards)} job cards")
            
            for card in job_cards[:50]:
                try:
                    # Extract title - try multiple selectors
                    title_link = None
                    
                    # Try finding title link directly
                    title_link = card.find('a', href=lambda x: x and '/jobs/view/' in x)
                    if not title_link:
                        # Try finding h3 with link
                        h3 = card.find('h3')
                        if h3:
                            title_link = h3.find('a')
                    if not title_link:
                        # Try any class with "title" in it
                        title_link = card.find('a', class_=lambda x: x and 'title' in str(x).lower())
                    if not title_link:
                        # Last resort: find any link with job in href
                        title_link = card.find('a', href=lambda x: x and '/job' in str(x).lower())
                    
                    if not title_link:
                        continue
                    
                    title = self.clean_text(title_link.get_text())
                    if not title or len(title) < 3:
                        continue
                    
                    # Get job URL
                    href = title_link.get('href', '')
                    if href.startswith('/'):
                        job_url = self.base_url + href
                    elif not href.startswith('http'):
                        job_url = self.base_url + '/' + href
                    else:
                        job_url = href
                    
                    # Extract company - try multiple selectors
                    company_elem = card.find('h4')  # Often in h4 tag
                    if not company_elem:
                        company_elem = card.find('a', href=lambda x: x and '/company/' in str(x))
                    if not company_elem:
                        company_elem = card.find('span', class_=lambda x: x and 'company' in str(x).lower())
                    if not company_elem:
                        company_elem = card.find('div', class_=lambda x: x and 'company' in str(x).lower())
                    if not company_elem:
                        # Try finding any subtitle
                        company_elem = card.find(class_=lambda x: x and 'subtitle' in str(x).lower())
                    company = self.clean_text(company_elem.get_text()) if company_elem else "Unknown"
                    if company == title:  # If company equals title, reset
                        company = "Unknown"
                    
                    # Extract location - try multiple selectors
                    location_elem = card.find('span', class_='job-search-card__location')
                    if not location_elem:
                        location_elem = card.find('span', class_='job-card-container__metadata-item')
                    if not location_elem:
                        location_elem = card.find('li', class_='job-search-card__location')
                    location = self.clean_text(location_elem.get_text()) if location_elem else ""
                    
                    # Check for promoted
                    card_text = str(card).lower()
                    is_promoted = (
                        'promoted' in card_text or
                        'sponsored' in card_text or
                        card.find('span', string=lambda s: s and 'promoted' in s.lower()) is not None
                    )
                    
                    # Extract date
                    date_elem = card.find('time')
                    posted_date = None
                    if date_elem:
                        posted_date = self.parse_date(date_elem.get('datetime', '') or date_elem.get_text())
                    
                    job_data = {
                        'job_id': self.generate_job_id(job_url, title, company),
                        'portal': self.portal_name,
                        'title': title,
                        'company': company,
                        'location': location,
                        'description': '',
                        'url': job_url,
                        'posted_date': posted_date,
                        'salary': '',
                        'job_type': search_query.get('job_type') or ('Part-time' if 'part time' in title.lower() else 'Full-time'),
                        'role_category': search_query.get('category'),
                        'is_promoted': is_promoted,
                        'is_sponsored': is_promoted,
                        'is_reposted': False,
                        'keywords': search_query['keywords'].split(),
                        'raw_data': {}
                    }
                    
                    # Promoted check
                    if self.is_promoted(card, job_data):
                        print(f"[LinkedIn] Filtered promoted: {title}")
                        continue
                    
                    # US-only location filter
                    if config.FILTER_US_ONLY and not self.is_us_location(location):
                        print(f"[LinkedIn] Filtered non-US location: {title} ({location})")
                        continue
                    if getattr(config, 'FILTER_INDIA_ONLY', False) and not self.is_india_location(location):
                        print(f"[{self.portal_name}] Filtered non-India: {title} ({location})")
                        continue
                    
                    jobs.append(job_data)
                    
                except Exception as e:
                    print(f"[LinkedIn] Error parsing job card: {e}")
                    continue
            
            print(f"[LinkedIn] Successfully extracted {len(jobs)} jobs")
            
        except Exception as e:
            print(f"[LinkedIn] Error during scraping: {e}")
            print("[LinkedIn] LinkedIn may require manual login or CAPTCHA solving")
        
        return jobs
