"""
Indeed job scraper using Selenium
"""
from typing import List, Dict
from urllib.parse import urlencode
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
from .selenium_base import SeleniumBaseScraper
import config


class IndeedScraperSelenium(SeleniumBaseScraper):
    def __init__(self, headless: bool = True):
        super().__init__("indeed", headless)
        self.base_url = "https://in.indeed.com" if getattr(config, "FILTER_INDIA_ONLY", False) else "https://www.indeed.com"
    
    def build_search_url(self, search_query: Dict) -> str:
        """Build Indeed search URL"""
        params = {
            'q': search_query['keywords'],
            'l': search_query.get('location', ''),
            'fromage': '1',  # Last 24 hours
            'sort': 'date',
        }
        if search_query.get('job_type') == 'Part-time' or 'part time' in search_query['keywords'].lower():
            params['jt'] = 'parttime'
        return f"{self.base_url}/jobs?{urlencode(params)}"
    
    def scrape(self, search_query: Dict) -> List[Dict]:
        """Scrape jobs from Indeed using Selenium"""
        jobs = []
        url = self.build_search_url(search_query)
        
        print(f"[Indeed] Scraping: {url}")
        
        try:
            # Navigate to the page
            self.navigate_to(url)
            
            # Wait for job cards to load
            self.wait_for_element(By.CSS_SELECTOR, 'div.job_seen_beacon, div.jobsearch-SerpJobCard', timeout=10)
            
            # Scroll to load more jobs
            self.scroll_slowly()
            
            # Small delay after scrolling
            self.human_like_delay(1, 2)
            
            # Get page source and parse with BeautifulSoup
            page_source = self.get_page_source()
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Find job cards (try multiple selectors for robustness)
            job_cards = soup.find_all('div', class_='job_seen_beacon')
            if not job_cards:
                job_cards = soup.find_all('div', class_='jobsearch-SerpJobCard')
            if not job_cards:
                job_cards = soup.find_all('div', {'data-jk': True})
            
            print(f"[Indeed] Found {len(job_cards)} job cards")
            
            for card in job_cards[:50]:  # Limit to first 50 jobs
                try:
                    # Extract job details
                    title_elem = card.find('h2', class_='jobTitle') or card.find('a', class_='jobtitle')
                    if not title_elem:
                        continue
                    
                    title_link = title_elem.find('a') if title_elem.name != 'a' else title_elem
                    if not title_link:
                        continue
                    
                    title = self.clean_text(title_link.get_text())
                    
                    # Get job URL
                    href = title_link.get('href', '')
                    if href.startswith('/'):
                        job_url = self.base_url + href
                    else:
                        job_url = href
                    
                    # Extract company
                    company_elem = (card.find('span', {'data-testid': 'company-name'}) or 
                                  card.find('span', class_='companyName') or
                                  card.find('span', class_='company'))
                    company = self.clean_text(company_elem.get_text()) if company_elem else "Unknown"
                    
                    # Extract location
                    location_elem = (card.find('div', {'data-testid': 'text-location'}) or
                                   card.find('div', class_='companyLocation') or
                                   card.find('span', class_='location'))
                    location = self.clean_text(location_elem.get_text()) if location_elem else ""
                    
                    # Check for sponsored/promoted
                    is_promoted = (
                        card.find('span', string=lambda s: s and 'sponsored' in s.lower()) is not None or
                        card.find('span', string=lambda s: s and 'promoted' in s.lower()) is not None or
                        'sponsored' in card.get('class', [])
                    )
                    
                    # Extract salary
                    salary_elem = (card.find('div', class_='salary-snippet') or
                                 card.find('span', class_='salaryText'))
                    salary = self.clean_text(salary_elem.get_text()) if salary_elem else ""
                    
                    # Extract job snippet/description
                    snippet_elem = (card.find('div', class_='job-snippet') or
                                  card.find('div', class_='summary'))
                    description = self.clean_text(snippet_elem.get_text()) if snippet_elem else ""
                    
                    # Extract posted date
                    date_elem = card.find('span', class_='date')
                    posted_date = self.parse_date(date_elem.get_text()) if date_elem else None
                    
                    job_data = {
                        'job_id': self.generate_job_id(job_url, title, company),
                        'portal': self.portal_name,
                        'title': title,
                        'company': company,
                        'location': location,
                        'description': description,
                        'url': job_url,
                        'posted_date': posted_date,
                        'salary': salary,
                        'job_type': search_query.get('job_type') or ('Part-time' if 'part time' in title.lower() else 'Full-time'),
                        'role_category': search_query.get('category'),
                        'is_promoted': is_promoted,
                        'is_sponsored': is_promoted,
                        'is_reposted': False,
                        'keywords': search_query['keywords'].split(),
                        'raw_data': {}
                    }
                    
                    # Additional promoted check
                    if self.is_promoted(card, job_data):
                        print(f"[Indeed] Filtered promoted: {title}")
                        continue
                    
                    # US-only location filter
                    if config.FILTER_US_ONLY and not self.is_us_location(location):
                        print(f"[Indeed] Filtered non-US location: {title} ({location})")
                        continue
                    if getattr(config, 'FILTER_INDIA_ONLY', False) and not self.is_india_location(location):
                        print(f"[{self.portal_name}] Filtered non-India: {title} ({location})")
                        continue
                    
                    jobs.append(job_data)
                    
                except Exception as e:
                    print(f"[Indeed] Error parsing job card: {e}")
                    continue
            
            print(f"[Indeed] Successfully extracted {len(jobs)} jobs")
            
        except Exception as e:
            print(f"[Indeed] Error during scraping: {e}")
        
        finally:
            # Don't close driver here - it will be reused
            pass
        
        return jobs
