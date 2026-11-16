"""
Main entry point for Job Alert Automation System with Selenium

This version uses browser automation to bypass anti-scraping measures.
"""
import sys
import time
import threading
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
import config
from database import JobDatabase
from scheduler_selenium import JobSchedulerSelenium
from dashboard import run_dashboard, notify_new_jobs
from notifications import NotificationManager


class JobAlertSystem:
    def __init__(self):
        self.db = JobDatabase()
        self.job_scheduler = JobSchedulerSelenium()
        self.notification_manager = NotificationManager()
        self.scheduler = BackgroundScheduler()
        self.running = False
    
    def scheduled_job_scraping(self):
        """Scheduled function to run job scraping"""
        try:
            # Get jobs before scraping
            jobs_before = set(job['job_id'] for job in self.db.get_recent_jobs(hours=24))
            
            # Run scraping cycle
            cycle_stats = self.job_scheduler.run_scraping_cycle()
            
            # Get new jobs after scraping
            jobs_after = self.db.get_recent_jobs(hours=24)
            new_jobs = [job for job in jobs_after if job['job_id'] not in jobs_before]
            
            # Send notifications for new jobs
            if new_jobs:
                self.notification_manager.send_notifications(new_jobs[:10])  # Limit to 10
                notify_new_jobs(new_jobs)
            
            # Cleanup old jobs once per day (at midnight-ish)
            current_hour = datetime.now().hour
            if current_hour == 0:
                self.job_scheduler.cleanup_old_jobs(days=7)
        
        except Exception as e:
            print(f"Error in scheduled scraping: {e}")
    
    def start(self):
        """Start the job alert system"""
        print("\n" + "="*70)
        print("  JOB ALERT AUTOMATION SYSTEM (Selenium Edition)")
        print("  Real-time job monitoring with browser automation")
        print("="*70 + "\n")
        
        print("Configuration:")
        print(f"  - Scrape Interval: {config.SCRAPE_INTERVAL_MINUTES} minutes")
        print(f"  - Enabled Portals: {', '.join(config.ENABLED_PORTALS)}")
        print(f"  - Total Search Queries: {len(config.JOB_SEARCH_QUERIES)}")
        print(f"  - Sampling Strategy: Every 3rd query to avoid blocks")
        print(f"  - Filter Promoted: {config.FILTER_PROMOTED}")
        print(f"  - Dashboard Port: {config.DASHBOARD_PORT}")
        print(f"  - Browser Mode: Headless (invisible)")
        print()
        
        # Initialize database
        print("Initializing database...")
        self.db.init_database()
        
        # Start dashboard FIRST (immediately available!)
        print("\nStarting web dashboard...")
        dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
        dashboard_thread.start()
        time.sleep(2)  # Give dashboard time to start
        
        print("\n" + "="*70)
        print("  [SUCCESS] DASHBOARD IS NOW LIVE!")
        print(f"  Dashboard: http://localhost:{config.DASHBOARD_PORT}")
        print("  Jobs will appear as they're scraped")
        print("="*70 + "\n")
        
        # Start scraping in background
        print("Starting initial scraping cycle in background...")
        print("NOTE: This uses real Chrome browsers in the background")
        print("Jobs will populate the dashboard in real-time!\n")
        
        # Run initial scraping in background thread
        initial_scrape_thread = threading.Thread(target=self.scheduled_job_scraping, daemon=True)
        initial_scrape_thread.start()
        
        # Schedule periodic scraping
        print(f"Scheduling scraping every {config.SCRAPE_INTERVAL_MINUTES} minutes...")
        self.scheduler.add_job(
            self.scheduled_job_scraping,
            'interval',
            minutes=config.SCRAPE_INTERVAL_MINUTES,
            id='job_scraping',
            replace_existing=True
        )
        
        self.scheduler.start()
        self.running = True
        
        print("\n" + "="*70)
        print("  [SUCCESS] SYSTEM FULLY OPERATIONAL!")
        print(f"  Open: http://localhost:{config.DASHBOARD_PORT}")
        print("  Press Ctrl+C to stop")
        print("="*70 + "\n")
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the job alert system"""
        print("\n\nShutting down...")
        self.running = False
        self.scheduler.shutdown()
        
        # Close browser sessions
        print("Closing browser sessions...")
        self.job_scheduler.close()
        
        # Display final stats
        stats = self.job_scheduler.get_stats()
        print("\nSession Statistics:")
        print(f"  - Total scraped: {stats['session_stats']['total_scraped']}")
        print(f"  - New jobs found: {stats['session_stats']['new_jobs']}")
        print(f"  - Duplicates skipped: {stats['session_stats']['duplicate_jobs']}")
        print(f"  - Filtered (promoted): {stats['session_stats']['filtered_jobs']}")
        print("\nDatabase Statistics:")
        print(f"  - Total jobs in DB: {stats['database_stats']['total_jobs']}")
        print(f"  - Fresh jobs (24h): {stats['database_stats']['fresh_jobs_24h']}")
        print("\nGoodbye!\n")
        sys.exit(0)


def main():
    """Main entry point"""
    print("\n[START] Starting Selenium-based job scraper...")
    print("This version uses browser automation to bypass blocking.\n")
    
    system = JobAlertSystem()
    system.start()


if __name__ == '__main__':
    main()
