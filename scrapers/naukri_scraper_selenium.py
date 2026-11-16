"""
Naukri.com job scraper using Selenium
"""
from typing import List, Dict, Optional
from urllib.parse import urlencode
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
from .selenium_base import SeleniumBaseScraper
import config
from datetime import datetime


class NaukriScraperSelenium(SeleniumBaseScraper):
    def __init__(self, headless: bool = True):
        super().__init__("naukri", headless)
        self.base_url = "https://www.naukri.com"
        
    def build_search_url(self, search_query: Dict) -> str:
        """Build Naukri search URL using modern SEO-friendly format"""
        import re
        
        # Clean and slugify keywords
        keywords = search_query['keywords'].lower()
        # Replace spaces or non-alphanumeric (excluding hyphens/underscores) with hyphens
        keywords = re.sub(r'[^a-z0-9\-_]', '-', keywords)
        # Collapse multiple hyphens
        keywords = re.sub(r'-+', '-', keywords)
        keywords = keywords.strip('-')
        
        location = search_query.get('location')
        if location:
            # Clean and slugify location
            location = location.lower()
            location = re.sub(r'[^a-z0-9\-_]', '-', location)
            location = re.sub(r'-+', '-', location)
            location = location.strip('-')
            
            if location == 'remote':
                return f"{self.base_url}/remote-{keywords}-jobs"
            else:
                return f"{self.base_url}/{keywords}-jobs-in-{location}"
        else:
            return f"{self.base_url}/{keywords}-jobs"
        
    def scrape(self, search_query: Dict) -> List[Dict]:
        """Scrape jobs from Naukri.com using Selenium and BeautifulSoup"""
        jobs = []
        url = self.build_search_url(search_query)
        
        print(f"[Naukri] Scraping: {url}")
        
        try:
            # Navigate to the page
            self.navigate_to(url)
            
            # Wait for job cards to load (increase timeout to 25 seconds)
            card_found = self.wait_for_element(By.CSS_SELECTOR, 'div.srp-jobtuple-wrapper', timeout=25)
            if not card_found:
                print("[Naukri] Warning: srp-jobtuple-wrapper not found, trying fallback selector 'div.jobTuple'")
                self.wait_for_element(By.CSS_SELECTOR, 'div.jobTuple', timeout=5)
                
            # Scroll to trigger lazy loading of all job cards
            self.scroll_slowly()
            
            # Small delay after scrolling
            self.human_like_delay(1, 2)
            
            # Get page source and parse with BeautifulSoup
            page_source = self.get_page_source()
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Find job cards
            job_cards = soup.find_all('div', class_='srp-jobtuple-wrapper')
            if not job_cards:
                job_cards = soup.find_all('div', class_='jobTuple')
                
            print(f"[Naukri] Found {len(job_cards)} job cards on page")
            
            for card in job_cards[:50]:  # Limit to first 50 jobs
                try:
                    # Extract job title and link
                    title_elem = card.find('a', class_='title')
                    if not title_elem:
                        continue
                        
                    title = self.clean_text(title_elem.get_text())
                    
                    # Get job URL
                    href = title_elem.get('href', '')
                    if not href:
                        continue
                    if href.startswith('/'):
                        job_url = self.base_url + href
                    else:
                        job_url = href
                        
                    # Extract company name
                    company_elem = card.find('a', class_='comp-name') or card.find('div', class_='companyinfo')
                    company = self.clean_text(company_elem.get_text()) if company_elem else "Unknown"
                    
                    # Extract location
                    location_elem = card.find('span', class_='loc-wrap') or card.find('span', class_='locWdth')
                    if not location_elem:
                        # Fallback for location icon sibling
                        loc_icon = card.find('span', class_='ni-job-tuple-icon-location')
                        if loc_icon and loc_icon.parent:
                            location_elem = loc_icon.parent
                    location = self.clean_text(location_elem.get_text()) if location_elem else ""
                    
                    # Extract experience required
                    exp_elem = card.find('span', class_='exp-wrap') or card.find('span', class_='expwdth') or card.find('span', class_='exp')
                    if not exp_elem:
                        exp_icon = card.find('span', class_='ni-job-tuple-icon-experience')
                        if exp_icon and exp_icon.parent:
                            exp_elem = exp_icon.parent
                    experience = self.clean_text(exp_elem.get_text()) if exp_elem else "Not Specified"
                    
                    # Extract salary
                    salary_elem = card.find('span', class_='sal-wrap') or card.find('span', class_='salWdth') or card.find('span', class_='sal')
                    if not salary_elem:
                        sal_icon = card.find('span', class_='ni-job-tuple-icon-salary')
                        if sal_icon and sal_icon.parent:
                            salary_elem = sal_icon.parent
                    salary = self.clean_text(salary_elem.get_text()) if salary_elem else "Not Specified"
                    
                    # Extract description snippet
                    desc_elem = card.find('span', class_='job-desc') or card.find('div', class_='job-desc')
                    description = self.clean_text(desc_elem.get_text()) if desc_elem else ""
                    
                    # Extract skills/tags
                    skills = []
                    tags_container = card.find('ul', class_='tags-gt') or card.find('ul', class_='tags-li') or card.find('div', class_='tags-gt')
                    if tags_container:
                        skill_tags = tags_container.find_all('li')
                        skills = [self.clean_text(tag.get_text()) for tag in skill_tags if tag]
                        
                    # Check if promoted/sponsored
                    is_promoted = (
                        'featured' in str(card.get('class', [])).lower() or
                        card.find('span', class_='featured') is not None or
                        card.find('span', string=lambda s: s and 'premium' in s.lower()) is not None
                    )
                    
                    job_data = {
                        'job_id': self.generate_job_id(job_url, title, company),
                        'portal': self.portal_name,
                        'title': title,
                        'company': company,
                        'location': location,
                        'description': f"Experience: {experience}. Description: {description}",
                        'url': job_url,
                        'posted_date': datetime.now().isoformat(),  # Fallback to current time
                        'salary': salary,
                        'job_type': search_query.get('job_type') or ('Part-time' if 'part time' in title.lower() else 'Full-time'),
                        'role_category': search_query.get('category'),
                        'is_promoted': is_promoted,
                        'is_sponsored': is_promoted,
                        'is_reposted': False,
                        'keywords': search_query['keywords'].split() + skills[:5],
                        'raw_data': {
                            'experience': experience,
                            'skills': skills
                        }
                    }
                    
                    # Location filtering
                    if config.FILTER_US_ONLY and not self.is_us_location(location):
                        print(f"[Naukri] Filtered non-US location: {title} ({location})")
                        continue
                        
                    if getattr(config, 'FILTER_INDIA_ONLY', False) and not self.is_india_location(location):
                        print(f"[Naukri] Filtered non-India: {title} ({location})")
                        continue
                        
                    if not self.is_promoted(card, job_data):
                        jobs.append(job_data)
                    else:
                        print(f"[Naukri] Filtered promoted: {title}")
                        
                except Exception as e:
                    print(f"[Naukri] Error parsing job card: {e}")
                    continue
                    
            print(f"[Naukri] Successfully extracted {len(jobs)} jobs")
            
        except Exception as e:
            print(f"[Naukri] Error during scraping: {e}")
            
        return jobs
