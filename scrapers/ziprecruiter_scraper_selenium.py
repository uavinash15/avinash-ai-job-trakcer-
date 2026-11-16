"""
ZipRecruiter job scraper using Selenium
"""
from typing import List, Dict
from urllib.parse import urlencode
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
from .selenium_base import SeleniumBaseScraper
import config


class ZipRecruiterScraperSelenium(SeleniumBaseScraper):
    def __init__(self, headless: bool = True):
        super().__init__("ziprecruiter", headless)
        self.base_url = "https://www.ziprecruiter.com"
    
    def build_search_url(self, search_query: Dict) -> str:
        """Build ZipRecruiter search URL"""
        params = {
            'search': search_query['keywords'],
            'location': search_query.get('location', ''),
            'days': 1,  # Last 1 day
        }
        if search_query.get('job_type') == 'Part-time' or 'part time' in search_query['keywords'].lower():
            params['refine_by_employment_type'] = 'employment_type:part_time'
        return f"{self.base_url}/jobs-search?{urlencode(params)}"
    
    def scrape(self, search_query: Dict) -> List[Dict]:
        """Scrape jobs from ZipRecruiter using Selenium"""
        jobs = []
        url = self.build_search_url(search_query)
        
        print(f"[ZipRecruiter] Scraping: {url}")
        
        try:
            # Navigate to the page
            self.navigate_to(url)
            
            # Wait a bit for page to load
            self.human_like_delay(3, 5)
            
            # Scroll to load more
            self.scroll_slowly()
            self.human_like_delay(2, 3)
            
            # Get page source
            page_source = self.get_page_source()
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Find job cards - ZipRecruiter uses 'article.job_result' as main container
            job_cards = []
            
            # Primary selector: article with job_result class (verified from GitHub code)
            job_cards = soup.find_all('article', class_='job_result')
            
            # Fallback 1: Look for any article tag (they may have obfuscated classes)
            if not job_cards:
                job_cards = soup.find_all('article')
            
            # Fallback 2: Find divs with data-job-id attribute
            if not job_cards:
                job_cards = soup.find_all('div', {'data-job-id': True})
            
            # Fallback 3: Find by job link pattern
            if not job_cards:
                job_links = soup.find_all('a', href=lambda x: x and '/job/' in str(x))
                if job_links:
                    parents = []
                    for link in job_links:
                        parent = link.find_parent('article') or link.find_parent('div', class_=lambda x: x and 'job' in str(x).lower())
                        if parent and parent not in parents:
                            parents.append(parent)
                    job_cards = parents
            
            print(f"[ZipRecruiter] Found {len(job_cards)} job cards")
            
            for card in job_cards[:50]:
                try:
                    # ZipRecruiter structure: h2 contains job title, a[href*='/co/'] is company
                    
                    # 1. Extract job title from h2 tag
                    title_elem = card.find('h2')
                    if not title_elem:
                        title_elem = card.find('a', class_=lambda x: x and 'job_title' in str(x).lower())
                    if not title_elem:
                        title_elem = card.find('a', href=lambda x: x and '/jobs/' in str(x))
                    
                    if not title_elem:
                        continue
                    
                    title = self.clean_text(title_elem.get_text())
                    if not title or len(title) < 3:
                        continue
                    
                    # 2. Get job URL from title or first link with /jobs/ or /job/
                    job_url = None
                    if title_elem.name == 'a':
                        href = title_elem.get('href', '')
                    else:
                        link = title_elem.find('a')
                        href = link.get('href', '') if link else ''
                    
                    if not href:
                        # Try any link in the card
                        any_link = card.find('a', href=lambda x: x and ('/job' in str(x) or '/c/' in str(x)))
                        href = any_link.get('href', '') if any_link else ''
                    
                    if not href:
                        continue
                    
                    # Build full URL
                    if href.startswith('/'):
                        job_url = self.base_url + href
                    elif not href.startswith('http'):
                        job_url = self.base_url + '/' + href
                    else:
                        job_url = href
                    
                    # 3. Extract company - look for a[href*='/co/'] or a[href*='/c/']
                    company = "Unknown"
                    company_link = card.find('a', href=lambda x: x and ('/co/' in str(x) or '/c/' in str(x)))
                    if company_link:
                        company = self.clean_text(company_link.get_text())
                    else:
                        # Try extracting from classes with 'company' in name
                        company_elem = card.find(class_=lambda x: x and 'company' in str(x).lower())
                        if company_elem:
                            company = self.clean_text(company_elem.get_text())
                        else:
                            # Parse from URL if available
                            if '/co/' in href:
                                try:
                                    company_slug = href.split('/co/')[1].split('/')[0]
                                    company = company_slug.replace('-', ' ').title()
                                except:
                                    pass
                    
                    # Don't let company be the same as title
                    if company == title or not company or len(company) < 2:
                        company = "Unknown"
                    
                    # 4. Extract location
                    location = ""
                    location_elem = card.find(class_=lambda x: x and 'location' in str(x).lower())
                    if location_elem:
                        location = self.clean_text(location_elem.get_text())
                    
                    # Try URL pattern if no location found
                    if not location and '/in-' in href:
                        try:
                            location_slug = href.split('/in-')[1].split('/')[0].split('?')[0]
                            location = location_slug.replace('-', ' ').title()
                        except:
                            pass
                    
                    # Fallback to search location
                    if not location:
                        location = search_query.get('location', '')
                    
                    # 5. Extract salary
                    salary = ""
                    salary_elem = card.find(class_=lambda x: x and 'salary' in str(x).lower())
                    if salary_elem:
                        salary = self.clean_text(salary_elem.get_text())
                    
                    # 6. Extract description/snippet
                    description = ""
                    desc_elem = card.find('p', class_=lambda x: x and 'snippet' in str(x).lower())
                    if not desc_elem:
                        desc_elem = card.find('div', class_=lambda x: x and 'summary' in str(x).lower())
                    if desc_elem:
                        description = self.clean_text(desc_elem.get_text())
                    
                    # 7. Check for promoted/featured
                    is_promoted = bool(
                        card.find(string=lambda s: s and 'featured' in str(s).lower()) or
                        card.find(class_=lambda x: x and 'featured' in str(x).lower())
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
                        print(f"[ZipRecruiter] Filtered promoted: {title}")
                        continue
                    
                    # US-only location filter
                    if config.FILTER_US_ONLY and not self.is_us_location(location):
                        print(f"[ZipRecruiter] Filtered non-US location: {title} ({location})")
                        continue
                    if getattr(config, 'FILTER_INDIA_ONLY', False) and not self.is_india_location(location):
                        print(f"[{self.portal_name}] Filtered non-India: {title} ({location})")
                        continue
                    
                    jobs.append(job_data)
                    
                except Exception as e:
                    print(f"[ZipRecruiter] Error parsing job card: {e}")
                    continue
            
            print(f"[ZipRecruiter] Successfully extracted {len(jobs)} jobs")
            
        except Exception as e:
            print(f"[ZipRecruiter] Error during scraping: {e}")
        
        return jobs
