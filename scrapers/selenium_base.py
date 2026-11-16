"""
Selenium-based scraper with anti-detection measures
"""
import time
import random
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import config


class SeleniumBaseScraper:
    """Enhanced base scraper using Selenium with anti-detection"""
    
    def __init__(self, portal_name: str, headless: bool = True):
        self.portal_name = portal_name
        self.headless = headless
        self.driver = None
        self._setup_driver()
    
    def _setup_driver(self):
        """Setup Chrome driver with anti-detection measures"""
        chrome_options = Options()
        
        # Anti-detection measures
        if self.headless:
            chrome_options.add_argument('--headless=new')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Realistic window size
        chrome_options.add_argument('--window-size=1920,1080')
        
        # Random User-Agent rotation
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        chrome_options.add_argument(f'user-agent={random.choice(user_agents)}')
        
        # Disable images for faster loading (optional)
        # chrome_options.add_experimental_option('prefs', {'profile.managed_default_content_settings.images': 2})
        
        try:
            driver_path = None
            try:
                raw_path = ChromeDriverManager().install()
                import os, stat
                base_dir = os.path.dirname(raw_path)
                
                # Search for the real chromedriver binary
                candidates = [
                    os.path.join(base_dir, "chromedriver"),
                    os.path.join(base_dir, "chromedriver.exe"),
                    raw_path
                ]
                for cand in candidates:
                    if os.path.isfile(cand) and not cand.endswith("THIRD_PARTY_NOTICES.chromedriver"):
                        try:
                            # Ensure executable permission on Linux/Mac
                            os.chmod(cand, os.stat(cand).st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
                        except Exception:
                            pass
                        driver_path = cand
                        break
            except Exception as e:
                print(f"[SeleniumBase] ChromeDriverManager info: {e}")

            if driver_path:
                service = Service(driver_path)
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            else:
                self.driver = webdriver.Chrome(options=chrome_options)
            
            # Execute CDP commands to hide automation
            self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                'userAgent': self.driver.execute_script('return navigator.userAgent').replace('Headless', '')
            })
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
        except Exception as e:
            print(f"Error setting up Chrome driver: {e}")
            raise
    
    def human_like_delay(self, min_seconds: float = 2, max_seconds: float = 5):
        """Add random delay to simulate human behavior"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def scroll_slowly(self):
        """Scroll page like a human"""
        try:
            # Get page height
            total_height = self.driver.execute_script("return document.body.scrollHeight")
            
            # Scroll in chunks
            scroll_position = 0
            scroll_increment = random.randint(300, 500)
            
            while scroll_position < total_height:
                scroll_position += scroll_increment
                self.driver.execute_script(f"window.scrollTo(0, {scroll_position});")
                time.sleep(random.uniform(0.3, 0.8))
                
                # Update total height (for infinite scroll pages)
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height > total_height:
                    total_height = new_height
                
                # Don't scroll forever
                if scroll_position > 10000:
                    break
                    
        except Exception as e:
            print(f"Error during scrolling: {e}")
    
    def wait_for_element(self, by: By, value: str, timeout: int = 10):
        """Wait for element to be present"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            print(f"Timeout waiting for element: {value}")
            return None
    
    def get_page_source(self) -> str:
        """Get page source after JavaScript rendering"""
        return self.driver.page_source
    
    def navigate_to(self, url: str):
        """Navigate to URL with human-like behavior"""
        try:
            self.driver.get(url)
            self.human_like_delay(2, 4)
        except Exception as e:
            print(f"Error navigating to {url}: {e}")
            raise
    
    def close(self):
        """Close the browser"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.close()
    
    def generate_job_id(self, url: str, title: str, company: str) -> str:
        """Generate unique job ID"""
        import hashlib
        unique_string = f"{url}_{title}_{company}"
        return hashlib.md5(unique_string.encode()).hexdigest()
    
    def is_promoted(self, job_element, job_data: Dict) -> bool:
        """Check if job is promoted/sponsored with visa sponsorship protection"""
        if not config.FILTER_PROMOTED:
            return False
        
        text_content = str(job_element).lower()
        title = job_data.get('title', '').lower()
        description = job_data.get('description', '').lower()
        all_text = f"{text_content} {title} {description}"
        
        # Check for visa sponsorship keywords first
        for safe_keyword in config.SAFE_KEYWORDS:
            if safe_keyword in all_text:
                return False
        
        # Check for promoted keywords
        for keyword in config.PROMOTED_KEYWORDS:
            if keyword in all_text:
                return True
        
        return False
    
    def is_us_location(self, location: str) -> bool:
        """Check if job location is in the United States"""
        if not location:
            return True  # If no location, don't filter out
        
        location_lower = location.lower()
        
        # US indicators
        us_keywords = [
            'united states', 'usa', ', us', ' us ', 'remote',
            # US States (full names)
            'alabama', 'alaska', 'arizona', 'arkansas', 'california', 'colorado', 
            'connecticut', 'delaware', 'florida', 'georgia', 'hawaii', 'idaho', 
            'illinois', 'indiana', 'iowa', 'kansas', 'kentucky', 'louisiana', 
            'maine', 'maryland', 'massachusetts', 'michigan', 'minnesota', 
            'mississippi', 'missouri', 'montana', 'nebraska', 'nevada', 
            'new hampshire', 'new jersey', 'new mexico', 'new york', 
            'north carolina', 'north dakota', 'ohio', 'oklahoma', 'oregon', 
            'pennsylvania', 'rhode island', 'south carolina', 'south dakota', 
            'tennessee', 'texas', 'utah', 'vermont', 'virginia', 'washington', 
            'west virginia', 'wisconsin', 'wyoming'
        ]
        
        # Check for US keywords
        for keyword in us_keywords:
            if keyword in location_lower:
                return True
        
        # Check for state abbreviations (e.g., "San Francisco, CA")
        import re
        state_pattern = r',\s*(AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY)(\s|$|,)'
        if re.search(state_pattern, location, re.IGNORECASE):
            return True
        
        # Non-US indicators (reject these)
        non_us_keywords = [
            'uk', 'united kingdom', 'london', 'manchester', 'birmingham', 'england', 'scotland',
            'canada', 'toronto', 'vancouver', 'montreal', 'ottawa',
            'australia', 'sydney', 'melbourne', 'brisbane',
            'india', 'bangalore', 'mumbai', 'delhi', 'hyderabad', 'pune', 'chennai',
            'germany', 'berlin', 'munich', 'frankfurt',
            'france', 'paris', 'lyon',
            'netherlands', 'amsterdam',
            'ireland', 'dublin',
            'singapore',
            'italy', 'rome', 'milan',
            'spain', 'madrid', 'barcelona',
            'poland', 'warsaw',
            'hungary', 'budapest',
            'brazil', 'mexico', 'argentina',
            'japan', 'tokyo',
            'china', 'beijing', 'shanghai'
        ]
        
        for keyword in non_us_keywords:
            if keyword in location_lower:
                return False
        
        # If we can't determine, allow it (better to include than exclude legitimate US jobs)
        return True
    
    def is_india_location(self, location: str) -> bool:
        """Check if job location is in India"""
        if not location:
            return True  # If no location specified, don't filter out
        
        location_lower = location.lower()
        
        # India indicators
        india_keywords = [
            'india', 'bangalore', 'bengaluru', 'mumbai', 'delhi', 'ncr', 'noida', 'gurgaon', 'gurugram',
            'pune', 'chennai', 'hyderabad', 'kolkata', 'ahmedabad', 'kochi', 'cochin', 'jaipur', 'indore',
            'chandigarh', 'coimbatore', 'nagpur', 'mysore', 'mysuru', 'trivandrum', 'thiruvananthapuram',
            'vizag', 'visakhapatnam', 'lucknow', 'bhopal', 'vadodara', 'surat', 'patna', 'bhubaneswar',
            'remote', 'hybrid', 'work from home'
        ]
        
        for keyword in india_keywords:
            if keyword in location_lower:
                return True
                
        return False
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        import re
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def parse_date(self, date_string: str) -> Optional[str]:
        """Parse date string to ISO format"""
        import re
        if not date_string:
            return None
        
        date_string = date_string.lower().strip()
        
        try:
            if 'just posted' in date_string or 'today' in date_string:
                return datetime.now().isoformat()
            
            if 'hour' in date_string:
                match = re.search(r'(\d+)', date_string)
                if match:
                    hours = int(match.group(1))
                    return (datetime.now() - timedelta(hours=hours)).isoformat()
            
            if 'day' in date_string:
                match = re.search(r'(\d+)', date_string)
                if match:
                    days = int(match.group(1))
                    return (datetime.now() - timedelta(days=days)).isoformat()
            
            if 'week' in date_string:
                match = re.search(r'(\d+)', date_string)
                if match:
                    weeks = int(match.group(1))
                    return (datetime.now() - timedelta(weeks=weeks)).isoformat()
            
            return datetime.now().isoformat()
        except:
            return None
    
    def scrape(self, search_query: Dict) -> List[Dict]:
        """
        Scrape jobs from the portal
        Must be implemented by subclasses
        """
        raise NotImplementedError("Subclasses must implement scrape method")
