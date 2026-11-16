"""
Job scraping scheduler using Selenium-based scrapers
"""
from datetime import datetime
from typing import List, Dict
import config
import re
from database import JobDatabase
from recruiter_finder import find_recruiter_contact
from scrapers.indeed_scraper_selenium import IndeedScraperSelenium
from scrapers.dice_scraper_selenium import DiceScraperSelenium
from scrapers.glassdoor_scraper_selenium import GlassdoorScraperSelenium
from scrapers.ziprecruiter_scraper_selenium import ZipRecruiterScraperSelenium
from scrapers.linkedin_scraper_selenium import LinkedInScraperSelenium
from scrapers.naukri_scraper_selenium import NaukriScraperSelenium
import config


class JobSchedulerSelenium:
    def __init__(self):
        self.db = JobDatabase()
        self.scrapers = {}
        self.selenium_scrapers = []  # Track which ones to close
        self.last_run = None
        self.stats = {
            'total_scraped': 0,
            'new_jobs': 0,
            'duplicate_jobs': 0,
            'filtered_jobs': 0
        }
        self._init_scrapers()
    
    def _init_scrapers(self):
        """Initialize scrapers for enabled portals"""
        print("Initializing Selenium-based scrapers...")
        
        # Get LinkedIn credentials from config if available
        linkedin_email = getattr(config, 'LINKEDIN_EMAIL', None)
        linkedin_password = getattr(config, 'LINKEDIN_PASSWORD', None)
        
        # Selenium scrapers (browser automation)
        if 'indeed' in config.ENABLED_PORTALS:
            print("  - Indeed (Selenium) [Enabled]")
            scraper = IndeedScraperSelenium(headless=True)
            self.scrapers['indeed'] = scraper
            self.selenium_scrapers.append(scraper)
        
        if 'naukri' in config.ENABLED_PORTALS:
            print("  - Naukri (Selenium) [Enabled]")
            scraper = NaukriScraperSelenium(headless=True)
            self.scrapers['naukri'] = scraper
            self.selenium_scrapers.append(scraper)
        
        if 'dice' in config.ENABLED_PORTALS:
            print("  - Dice (Selenium) [Enabled]")
            scraper = DiceScraperSelenium(headless=True)
            self.scrapers['dice'] = scraper
            self.selenium_scrapers.append(scraper)
        
        if 'glassdoor' in config.ENABLED_PORTALS:
            print("  - Glassdoor (Selenium) [Enabled]")
            scraper = GlassdoorScraperSelenium(headless=True)
            self.scrapers['glassdoor'] = scraper
            self.selenium_scrapers.append(scraper)
        
        if 'ziprecruiter' in config.ENABLED_PORTALS:
            print("  - ZipRecruiter (Selenium) [Enabled]")
            scraper = ZipRecruiterScraperSelenium(headless=True)
            self.scrapers['ziprecruiter'] = scraper
            self.selenium_scrapers.append(scraper)
        
        if 'linkedin' in config.ENABLED_PORTALS:
            if linkedin_email and linkedin_password:
                print("  - LinkedIn (Selenium with login) [Enabled]")
                scraper = LinkedInScraperSelenium(headless=True, email=linkedin_email, password=linkedin_password)
                self.scrapers['linkedin'] = scraper
                self.selenium_scrapers.append(scraper)
            else:
                print("  - LinkedIn (Selenium without login) [Enabled]")
                print("    Note: LinkedIn works better with login credentials")
                print("    Add LINKEDIN_EMAIL and LINKEDIN_PASSWORD to config.py")
                scraper = LinkedInScraperSelenium(headless=True)
                self.scrapers['linkedin'] = scraper
                self.selenium_scrapers.append(scraper)
        
        print(f"Total scrapers initialized: {len(self.scrapers)}\n")
    
    def run_scraping_cycle(self):
        """Run a single scraping cycle for all portals"""
        print(f"\n{'='*60}")
        print(f"Starting scraping cycle at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        
        cycle_stats = {
            'total_scraped': 0,
            'new_jobs': 0,
            'duplicate_jobs': 0,
            'filtered_jobs': 0
        }
        
        # Prioritize searches as requested:
        # 1. Part-Time IT & Technical roles FIRST
        # 2. Part-Time Non-Technical & Non-IT roles SECOND
        # 3. Full-Time roles sampled to avoid rate limiting
        pt_tech_it = [q for q in config.JOB_SEARCH_QUERIES if q.get('job_type') == 'Part-time' and q.get('category') in ('Technical', 'IT')]
        pt_non_tech = [q for q in config.JOB_SEARCH_QUERIES if q.get('job_type') == 'Part-time' and q.get('category') == 'Non-Technical']
        ft_queries = [q for q in config.JOB_SEARCH_QUERIES if q.get('job_type') != 'Part-time']

        queries_to_run = pt_tech_it + pt_non_tech + ft_queries[::4]
        
        print(f"Running {len(queries_to_run)} searches: {len(pt_tech_it)} Part-Time IT/Tech, {len(pt_non_tech)} Part-Time Non-Tech, {len(ft_queries[::4])} Full-Time sampled")
        print(f"Part-time IT & Technical roles will execute FIRST.\n")
        
        for search_query in queries_to_run:
            print(f"\nSearching for: {search_query['keywords']} in {search_query.get('location', 'Any Location')}")
            print("-" * 60)
            
            for portal_name, scraper in self.scrapers.items():
                try:
                    print(f"[{portal_name}] Starting...")
                    jobs = scraper.scrape(search_query)
                    cycle_stats['total_scraped'] += len(jobs)
                    
                    # Process and store jobs
                    for job in jobs:
                        # Apply filters
                        if config.FILTER_PROMOTED and (job['is_promoted'] or job['is_sponsored']):
                            cycle_stats['filtered_jobs'] += 1
                            continue
                            
                        # Strict Experience Filter: Skip jobs explicitly asking for > 3 years
                        desc = job.get('description', '').lower()
                        exp_matches = re.findall(r'(\d+)\s*(?:\+|to|-)?\s*(\d+)?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp)', desc)
                        skip_due_to_exp = False
                        for match in exp_matches:
                            min_exp = int(match[0])
                            # E.g., "5 years" -> min_exp=5. "3-5 years" -> min_exp=3.
                            if min_exp > 3:
                                skip_due_to_exp = True
                                break
                                
                        if skip_due_to_exp:
                            cycle_stats['filtered_jobs'] += 1
                            continue
                        
                        # Check if job already exists
                        if self.db.job_exists(job['job_id']):
                            cycle_stats['duplicate_jobs'] += 1
                            continue
                        
                        # Calculate Resume Match Score
                        from resume_scorer import calculate_match_score
                        # Try to get description, default to empty
                        desc = job.get('description', '')
                        if not desc and job.get('raw_data'):
                            desc = job.get('raw_data', {}).get('description', '')
                            
                        match_score = calculate_match_score(job.get('title', ''), desc)
                        job['resume_match_score'] = match_score
                        
                        # We will NOT reject jobs anymore based on this score.
                        # The scraping snippets are too short to accurately judge a 70% match.
                        
                        # Extract HR/Recruiter emails using the safe contact finder
                        contact_info = find_recruiter_contact(job)
                        if contact_info and contact_info.get('email'):
                            job['hr_emails'] = [contact_info['email']]
                        else:
                            job['hr_emails'] = []

                        # Add new job to database
                        if self.db.add_job(job):
                            cycle_stats['new_jobs'] += 1
                            print(f"  [NEW] New job: {job['title']} at {job['company']}")
                
                except Exception as e:
                    print(f"  [ERROR] Error scraping {portal_name}: {e}")
        
        # Run Google Dorking Search for ATS systems
        try:
            print(f"\n[Google Dorking] Starting ATS search...")
            from google_dorking_scraper import run_dorking_search
            dork_jobs = run_dorking_search()
            cycle_stats['total_scraped'] += len(dork_jobs)
            
            for job in dork_jobs:
                job['portal'] = 'google_dorking'
                if not self.db.job_exists(job['job_id']):
                    from resume_scorer import calculate_match_score
                    match_score = calculate_match_score(job.get('title', ''), '')
                    job['resume_match_score'] = match_score
                    
                    contact_info = find_recruiter_contact(job)
                    job['hr_emails'] = [contact_info['email']] if contact_info and contact_info.get('email') else []
                    if self.db.add_job(job):
                        cycle_stats['new_jobs'] += 1
                        print(f"  [NEW DORK] {job['title']} at {job['company']}")
        except Exception as e:
            print(f"  [ERROR] Google Dorking failed: {e}")
            
        # Update overall stats
        self.stats['total_scraped'] += cycle_stats['total_scraped']
        self.stats['new_jobs'] += cycle_stats['new_jobs']
        self.stats['duplicate_jobs'] += cycle_stats['duplicate_jobs']
        self.stats['filtered_jobs'] += cycle_stats['filtered_jobs']
        
        self.last_run = datetime.now()
        
        print(f"\n{'='*60}")
        print(f"Scraping cycle completed at {self.last_run.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Cycle Stats:")
        print(f"  - Total scraped: {cycle_stats['total_scraped']}")
        print(f"  - New jobs added: {cycle_stats['new_jobs']}")
        print(f"  - Duplicates skipped: {cycle_stats['duplicate_jobs']}")
        print(f"  - Filtered (promoted): {cycle_stats['filtered_jobs']}")
        print(f"{'='*60}\n")
        
        # Automatically refresh both Excel Skill Trackers (AI/DS + QA separate)
        try:
            from skill_tracker import analyze_skills
            analyze_skills()
        except Exception as e:
            print(f"Note: Could not auto-refresh AI skill tracker: {e}")

        try:
            from qa_skill_tracker import analyze_qa_skills
            analyze_qa_skills()
        except Exception as e:
            print(f"Note: Could not auto-refresh QA skill tracker: {e}")
            
        return cycle_stats
    
    def get_stats(self) -> Dict:
        """Get scheduler statistics"""
        db_stats = self.db.get_statistics()
        
        return {
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'session_stats': self.stats,
            'database_stats': db_stats
        }
    
    def cleanup_old_jobs(self, days: int = 7):
        """Clean up old jobs from database"""
        deleted = self.db.cleanup_old_jobs(days)
        print(f"Cleaned up {deleted} jobs older than {days} days")
        return deleted
    
    def close(self):
        """Close all Selenium browsers"""
        print("\nClosing browser sessions...")
        for scraper in self.selenium_scrapers:
            try:
                scraper.close()
            except:
                pass
    
    def __del__(self):
        """Cleanup when scheduler is destroyed"""
        self.close()
