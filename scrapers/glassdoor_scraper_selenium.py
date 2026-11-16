"""
Glassdoor job scraper using Selenium
"""
from typing import List, Dict
from urllib.parse import urlencode
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
from .selenium_base import SeleniumBaseScraper
import config


class GlassdoorScraperSelenium(SeleniumBaseScraper):
    def __init__(self, headless: bool = True):
        super().__init__("glassdoor", headless)
        self.base_url = "https://www.glassdoor.com"
    
    def build_search_url(self, search_query: Dict) -> str:
        """Build Glassdoor search URL"""
        params = {
            'keyword': search_query['keywords'],
            'location': search_query.get('location', ''),
            'fromAge': 1,  # Last 1 day
        }
        if search_query.get('job_type') == 'Part-time' or 'part time' in search_query['keywords'].lower():
            params['jobType'] = 'parttime'
        return f"{self.base_url}/Job/jobs.htm?{urlencode(params)}"
    
    def scrape(self, search_query: Dict) -> List[Dict]:
        """Scrape jobs from Glassdoor using Selenium"""
        jobs = []
        url = self.build_search_url(search_query)
        
        print(f"[Glassdoor] Scraping: {url}")
        
        try:
            # Navigate to the page
            self.navigate_to(url)
            
            # Glassdoor might show a popup - try to close it
            try:
                self.human_like_delay(3, 5)
                # Look for close button on popup - try multiple selectors
                close_selectors = [
                    'button[class*="Close"]',
                    'span[class*="Close"]',
                    'button[aria-label*="Close"]',
                    'button[aria-label*="close"]',
                    '.CloseButton',
                    '[data-test="close"]'
                ]
                for selector in close_selectors:
                    close_button = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if close_button:
                        close_button[0].click()
                        self.human_like_delay(1, 2)
                        break
            except:
                pass  # No popup or couldn't close it
            
            # Wait a bit more for content to load
            self.human_like_delay(2, 3)
            
            # Scroll to load more
            self.scroll_slowly()
            self.human_like_delay(2, 3)
            
            # Get page source
            page_source = self.get_page_source()
            soup = BeautifulSoup(page_source, 'html.parser')
            open('glassdoor_debug.html', 'w', encoding='utf-8').write(page_source)

            # Find job cards - Glassdoor uses React-based classes (changes frequently)
            job_cards = []
            
            # Primary: Try React-style job listing class
            job_cards = soup.find_all('li', class_=lambda x: x and 'react-job-listing' in str(x).lower())
            
            # Fallback 1: Try data-test attribute (more stable)
            if not job_cards:
                job_cards = soup.find_all('li', {'data-test': lambda x: x and 'jobListing' in str(x)})
            
            # Fallback 2: Try older 'jl' class (legacy)
            if not job_cards:
                job_cards = soup.find_all('li', class_='jl')
            
            # Fallback 3: Any li with 'job' in the class
            if not job_cards:
                job_cards = soup.find_all('li', class_=lambda x: x and 'job' in str(x).lower())
            
            # Fallback 4: Find by structure - look for job links and get their parent li
            if not job_cards:
                job_links = soup.find_all('a', class_=lambda x: x and 'jobLink' in str(x))
                if job_links:
                    parents = []
                    for link in job_links:
                        parent = link.find_parent('li')
                        if parent and parent not in parents:
                            parents.append(parent)
                    job_cards = parents
            
                        # Fallback 5: Find real job-listing links only (exclude search/category pages)
            if not job_cards:
                def is_real_job_link(href):
                    if not href:
                        return False
                    h = str(href).lower()
                    # Real Glassdoor job postings contain 'job-listing' or end in a job-id pattern like '-JV_...'
                    if 'job-listing' in h or '_iv' in h or 'jobpostingid' in h:
                        return True
                    # Exclude known non-job pages
                    if 'srch_' in h or 'index.htm' in h or h.rstrip('/').endswith('jobs'):
                        return False
                    return False

                job_links = soup.find_all('a', href=is_real_job_link)
                if job_links:
                    parents = []
                    for link in job_links:
                        parent = link.find_parent('li') or link.find_parent('article')
                        if parent and parent not in parents:
                            parents.append(parent)
                    job_cards = parents

            # Fallback 6: li elements with a data-jobid attribute (Glassdoor's current React markup)
            if not job_cards:
                job_cards = soup.find_all('li', attrs={'data-jobid': True})
                if not job_cards:
                    job_cards = soup.find_all(attrs={'data-jobid': True})            
            print(f"[Glassdoor] Found {len(job_cards)} job cards")
            
            for card in job_cards[:50]:
                try:
                    # Glassdoor structure: Look for jobLink class or /job/ href patterns
                    
                    # 1. Extract job title - try multiple selectors
                    title_elem = None
                    
                    # Try React-based class names
                    title_elem = card.find('a', class_=lambda x: x and 'jobLink' in str(x))
                    if not title_elem:
                        title_elem = card.find('a', {'data-test': lambda x: x and 'job-link' in str(x).lower()})
                    if not title_elem:
                        # Try any link with /job/ in href
                        title_elem = card.find('a', href=lambda x: x and '/job' in str(x).lower())
                    if not title_elem:
                        # Try h2/h3 with link
                        for tag in ['h2', 'h3', 'h4']:
                            h_tag = card.find(tag)
                            if h_tag:
                                title_elem = h_tag.find('a') or h_tag
                                if title_elem:
                                    break
                    
                    if not title_elem:
                        continue
                    
                    title = self.clean_text(title_elem.get_text())
                    if not title or len(title) < 3:
                        continue
                    
                    # 2. Get job URL
                    if title_elem.name == 'a':
                        href = title_elem.get('href', '')
                    else:
                        link = title_elem.find('a')
                        href = link.get('href', '') if link else ''
                    
                    if not href:
                        continue
                    
                    # Build full URL
                    if href.startswith('/'):
                        job_url = self.base_url + href
                    elif not href.startswith('http'):
                        job_url = self.base_url + '/' + href
                    else:
                        job_url = href
                    
                    # 3. Extract company name
                    company = "Unknown"
                    # Try employer/company class patterns
                    company_elem = card.find('div', class_=lambda x: x and 'employer' in str(x).lower())
                    if not company_elem:
                        company_elem = card.find('span', class_=lambda x: x and 'employer' in str(x).lower())
                    if not company_elem:
                        company_elem = card.find('a', class_=lambda x: x and 'employer' in str(x).lower())
                    if not company_elem:
                        # Try data-test attribute
                        company_elem = card.find({'data-test': lambda x: x and 'employer' in str(x).lower()})
                    if not company_elem:
                        # Look for company in class name
                        company_elem = card.find(class_=lambda x: x and 'company' in str(x).lower())
                    
                    if company_elem:
                        company = self.clean_text(company_elem.get_text())
                    
                    # Don't let company be same as title
                    if company == title or not company or len(company) < 2:
                        company = "Unknown"
                    
                    # 4. Extract location
                    location = ""
                    location_elem = card.find('div', class_=lambda x: x and 'location' in str(x).lower())
                    if not location_elem:
                        location_elem = card.find('span', class_=lambda x: x and 'location' in str(x).lower())
                    if not location_elem:
                        location_elem = card.find({'data-test': lambda x: x and 'location' in str(x).lower()})
                    
                    if location_elem:
                        location = self.clean_text(location_elem.get_text())
                    
                    if not location:
                        location = search_query.get('location', '')
                    
                    # 5. Extract salary
                    salary = ""
                    salary_elem = card.find('span', class_=lambda x: x and ('salary' in str(x).lower() or 'pay' in str(x).lower()))
                    if not salary_elem:
                        salary_elem = card.find('div', class_=lambda x: x and 'salary' in str(x).lower())
                    if salary_elem:
                        salary = self.clean_text(salary_elem.get_text())
                    
                    # 6. Extract job description/snippet
                    description = ""
                    desc_elem = card.find('div', class_=lambda x: x and 'snippet' in str(x).lower())
                    if not desc_elem:
                        desc_elem = card.find('div', class_=lambda x: x and 'description' in str(x).lower())
                    if desc_elem:
                        description = self.clean_text(desc_elem.get_text())
                    
                    # 7. Check for promoted (Easy Apply is often promoted)
                    is_promoted = bool(
                        card.find(string=lambda s: s and 'easy apply' in str(s).lower()) or
                        card.find(class_=lambda x: x and 'featured' in str(x).lower()) or
                        card.find({'data-test': lambda x: x and 'featured' in str(x).lower()})
                    )
                    
                    job_data = {
                        'job_id': self.generate_job_id(job_url, title, company),
                        'portal': self.portal_name,
                        'title': title,
                        'company': company,
                        'location': location,
                        'description': description,
                        'url': job_url,
                        'posted_date': None,
                        'salary': salary,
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
                        print(f"[Glassdoor] Filtered promoted: {title}")
                        continue
                    
                    # US-only location filter
                    if config.FILTER_US_ONLY and not self.is_us_location(location):
                        print(f"[Glassdoor] Filtered non-US location: {title} ({location})")
                        continue
                    if getattr(config, 'FILTER_INDIA_ONLY', False) and not self.is_india_location(location):
                        print(f"[{self.portal_name}] Filtered non-India: {title} ({location})")
                        continue
                    
                    jobs.append(job_data)
                    
                except Exception as e:
                    print(f"[Glassdoor] Error parsing job card: {e}")
                    continue
            
            print(f"[Glassdoor] Successfully extracted {len(jobs)} jobs")
            
        except Exception as e:
            print(f"[Glassdoor] Error during scraping: {e}")
        
        return jobs
