"""
find_part_time_jobs.py
Scrapes part-time jobs across all enabled portals in the Job Tracker:
Priority 1: Part-Time IT & Technical roles
Priority 2: Part-Time Non-Technical roles
Stores discovered jobs into jobs.db with job_type='Part-time' and proper role_category.
Ensures no part-time or non-technical jobs enter the skills tracker sheets.
"""
import sys
import os
import re
import time
from datetime import datetime

import config
from database import JobDatabase
import role_classifier as rc
from recruiter_finder import find_recruiter_contact
from resume_scorer import calculate_match_score

# Scrapers
from scrapers.naukri_scraper_selenium import NaukriScraperSelenium
from scrapers.indeed_scraper_selenium import IndeedScraperSelenium
from scrapers.linkedin_scraper_selenium import LinkedInScraperSelenium
from scrapers.ziprecruiter_scraper_selenium import ZipRecruiterScraperSelenium
from scrapers.glassdoor_scraper_selenium import GlassdoorScraperSelenium
from google_dorking_scraper import run_dorking_search

def run_part_time_search():
    print("=" * 70)
    print("  PART-TIME JOBS DISCOVERY ENGINE")
    print("  Prioritizing: IT & Technical roles FIRST -> Non-Technical roles SECOND")
    print("  Portals: " + ", ".join(config.ENABLED_PORTALS) + " + ATS Discovery")
    print("=" * 70)

    db = JobDatabase()

    # Priority 1: IT & Technical Part-Time Roles
    priority_1_queries = [
        {"keywords": "Part Time Python Developer", "location": "India", "job_type": "Part-time", "category": "Technical"},
        {"keywords": "Part Time Python Developer", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
        {"keywords": "Part Time Data Analyst", "location": "India", "job_type": "Part-time", "category": "Technical"},
        {"keywords": "Part Time Data Analyst", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
        {"keywords": "Part Time QA Tester", "location": "India", "job_type": "Part-time", "category": "Technical"},
        {"keywords": "Part Time IT Support", "location": "India", "job_type": "Part-time", "category": "IT"},
        {"keywords": "Part Time IT Support", "location": "Remote", "job_type": "Part-time", "category": "IT"},
        {"keywords": "Part Time Technical Support", "location": "India", "job_type": "Part-time", "category": "IT"},
        {"keywords": "Part Time Web Developer", "location": "India", "job_type": "Part-time", "category": "Technical"},
    ]

    # Priority 2: Non-Technical Part-Time Roles
    priority_2_queries = [
        {"keywords": "Part Time Content Writer", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
        {"keywords": "Part Time Content Writer", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
        {"keywords": "Part Time Data Entry Operator", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
        {"keywords": "Part Time Digital Marketing", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
        {"keywords": "Part Time Customer Support", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
        {"keywords": "Part Time HR Recruiter", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
    ]

    scrapers = {}
    if 'naukri' in config.ENABLED_PORTALS:
        scrapers['naukri'] = NaukriScraperSelenium(headless=True)
    if 'linkedin' in config.ENABLED_PORTALS:
        scrapers['linkedin'] = LinkedInScraperSelenium(headless=True)
    if 'indeed' in config.ENABLED_PORTALS:
        scrapers['indeed'] = IndeedScraperSelenium(headless=True)
    if 'ziprecruiter' in config.ENABLED_PORTALS:
        scrapers['ziprecruiter'] = ZipRecruiterScraperSelenium(headless=True)
    if 'glassdoor' in config.ENABLED_PORTALS:
        scrapers['glassdoor'] = GlassdoorScraperSelenium(headless=True)

    total_added = 0
    total_found = 0

    def process_query_list(queries, phase_name):
        nonlocal total_added, total_found
        print(f"\n>>> STARTING {phase_name} ({len(queries)} target queries)")
        for q in queries:
            kw = q['keywords']
            loc = q.get('location', 'India')
            cat = q.get('category', 'Technical')
            print(f"\n--- Searching: [{cat}] '{kw}' in {loc} ---")

            for portal_name, scraper in scrapers.items():
                try:
                    print(f"[{portal_name}] Querying for '{kw}'...")
                    found_jobs = scraper.scrape(q)
                    print(f"[{portal_name}] Extracted {len(found_jobs)} jobs")
                    total_found += len(found_jobs)

                    for job in found_jobs:
                        # Ensure job_type is set to Part-time
                        job['job_type'] = 'Part-time'
                        job['role_category'] = cat

                        # Calculate match score
                        score = calculate_match_score(job.get('title', ''), job.get('description', ''))
                        job['resume_match_score'] = score

                        # Recruiter email extraction
                        contact = find_recruiter_contact(job)
                        if contact and contact.get('email'):
                            job['hr_emails'] = [contact['email']]

                        if db.add_job(job):
                            total_added += 1
                            print(f"  [+SAVED] ({portal_name}) [{cat}] {job['title']} at {job['company']}")
                        else:
                            # Already exists or filtered
                            pass
                except Exception as e:
                    print(f"  [ERROR] {portal_name}: {e}")

    try:
        # Phase 1: Technical and IT Part-Time Roles FIRST
        process_query_list(priority_1_queries, "PHASE 1: TECHNICAL & IT PART-TIME ROLES")

        # Phase 2: Non-Technical Part-Time Roles SECOND
        process_query_list(priority_2_queries, "PHASE 2: NON-TECHNICAL PART-TIME ROLES")

        # Phase 3: ATS Platforms via Google Dorking
        print("\n>>> STARTING PHASE 3: ATS PLATFORMS (Greenhouse, Lever, Wellfound, Internshala, etc.)")
        try:
            dork_jobs = run_dorking_search()
            print(f"[ATS Search] Found {len(dork_jobs)} jobs from ATS platforms")
            for job in dork_jobs:
                title = job.get('title', '')
                desc = job.get('description', '')
                job['job_type'] = rc.classify_job_type(title, desc)
                job['role_category'] = rc.classify_role_category(title, desc)
                if db.add_job(job):
                    total_added += 1
                    print(f"  [+SAVED] (ATS) [{job['role_category']}] {job['title']} at {job['company']}")
        except Exception as e:
            print(f"ATS search note: {e}")

    finally:
        print("\nClosing browser instances...")
        for name, scraper in scrapers.items():
            try:
                scraper.close()
            except Exception:
                pass

    print("\n" + "=" * 70)
    print(f"DISCOVERY COMPLETE: Found {total_found} listings, Added {total_added} new jobs.")
    print("=" * 70)

    # Verify Skills Tracker sheets integrity
    print("\nRefreshing Skill Trackers to verify exclusion of part-time / non-technical roles...")
    try:
        from skill_tracker import analyze_skills
        analyze_skills()
    except Exception as e:
        print(f"Skill tracker update note: {e}")

    try:
        from qa_skill_tracker import analyze_qa_skills
        analyze_qa_skills()
    except Exception as e:
        print(f"QA skill tracker update note: {e}")

if __name__ == "__main__":
    run_part_time_search()
