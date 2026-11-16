#!/usr/bin/env python3
"""
Database Viewer - Browse and query stored jobs
"""
import sqlite3
import json
from datetime import datetime, timedelta
from typing import Optional
import sys


class JobDatabaseViewer:
    def __init__(self, db_path: str = "jobs.db"):
        self.db_path = db_path
        
    def connect(self):
        """Create database connection"""
        return sqlite3.connect(self.db_path)
    
    def get_statistics(self):
        """Show database statistics"""
        conn = self.connect()
        cursor = conn.cursor()
        
        print("\n" + "="*70)
        print("  DATABASE STATISTICS")
        print("="*70)
        
        # Total jobs
        cursor.execute("SELECT COUNT(*) FROM jobs")
        total = cursor.fetchone()[0]
        print(f"\n📊 Total Jobs Stored: {total}")
        
        if total == 0:
            print("\n⚠️  No jobs in database yet. Run the scraper first!")
            conn.close()
            return
        
        # Jobs by time period
        now = datetime.now()
        for hours, label in [(1, "Last Hour"), (6, "Last 6 Hours"), (24, "Last 24 Hours"), (168, "Last 7 Days")]:
            cutoff = (now - timedelta(hours=hours)).isoformat()
            cursor.execute("SELECT COUNT(*) FROM jobs WHERE scraped_at > ?", (cutoff,))
            count = cursor.fetchone()[0]
            print(f"   - {label}: {count} jobs")
        
        # Fresh jobs (non-promoted)
        cutoff_24h = (now - timedelta(hours=24)).isoformat()
        cursor.execute("""
            SELECT COUNT(*) FROM jobs 
            WHERE scraped_at > ? 
            AND is_promoted = 0 AND is_sponsored = 0 AND is_reposted = 0
        """, (cutoff_24h,))
        fresh = cursor.fetchone()[0]
        print(f"\n✨ Fresh Jobs (24h, non-promoted): {fresh}")
        
        # Jobs by portal
        print("\n📍 Jobs by Portal (Last 24h):")
        cursor.execute("""
            SELECT portal, COUNT(*) as count 
            FROM jobs 
            WHERE scraped_at > ?
            GROUP BY portal
            ORDER BY count DESC
        """, (cutoff_24h,))
        for portal, count in cursor.fetchall():
            print(f"   - {portal.capitalize()}: {count} jobs")
        
        # Top companies
        print("\n🏢 Top 10 Companies (Last 24h):")
        cursor.execute("""
            SELECT company, COUNT(*) as count 
            FROM jobs 
            WHERE scraped_at > ? AND company != 'Unknown'
            GROUP BY company
            ORDER BY count DESC
            LIMIT 10
        """, (cutoff_24h,))
        for i, (company, count) in enumerate(cursor.fetchall(), 1):
            print(f"   {i}. {company}: {count} jobs")
        
        # Top locations
        print("\n🌍 Top 10 Locations (Last 24h):")
        cursor.execute("""
            SELECT location, COUNT(*) as count 
            FROM jobs 
            WHERE scraped_at > ? AND location != ''
            GROUP BY location
            ORDER BY count DESC
            LIMIT 10
        """, (cutoff_24h,))
        for i, (location, count) in enumerate(cursor.fetchall(), 1):
            print(f"   {i}. {location}: {count} jobs")
        
        conn.close()
        print("\n" + "="*70 + "\n")
    
    def view_recent_jobs(self, hours: int = 24, limit: int = 10):
        """View most recent jobs"""
        conn = self.connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        cursor.execute("""
            SELECT * FROM jobs 
            WHERE scraped_at > ?
            AND is_promoted = 0 AND is_sponsored = 0 AND is_reposted = 0
            ORDER BY scraped_at DESC
            LIMIT ?
        """, (cutoff, limit))
        
        jobs = cursor.fetchall()
        
        print(f"\n{'='*70}")
        print(f"  RECENT JOBS (Last {hours} hours, showing {min(len(jobs), limit)})")
        print('='*70)
        
        if not jobs:
            print("\n⚠️  No fresh jobs found in this time period")
            conn.close()
            return
        
        for i, job in enumerate(jobs, 1):
            print(f"\n{i}. {job['title']}")
            print(f"   Company: {job['company']}")
            print(f"   Location: {job['location'] or 'Not specified'}")
            print(f"   Portal: {job['portal'].capitalize()}")
            if job['salary']:
                print(f"   Salary: {job['salary']}")
            print(f"   Scraped: {job['scraped_at']}")
            print(f"   URL: {job['url'][:80]}...")
        
        conn.close()
        print(f"\n{'='*70}\n")
    
    def search_jobs(self, keyword: str, hours: int = 168):
        """Search jobs by keyword"""
        conn = self.connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        cursor.execute("""
            SELECT * FROM jobs 
            WHERE scraped_at > ?
            AND (
                title LIKE ? OR 
                company LIKE ? OR 
                description LIKE ? OR
                location LIKE ?
            )
            AND is_promoted = 0 AND is_sponsored = 0 AND is_reposted = 0
            ORDER BY scraped_at DESC
            LIMIT 50
        """, (cutoff, f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        
        jobs = cursor.fetchall()
        
        print(f"\n{'='*70}")
        print(f"  SEARCH RESULTS: '{keyword}' (Last {hours//24} days)")
        print('='*70)
        
        if not jobs:
            print(f"\n⚠️  No jobs found matching '{keyword}'")
            conn.close()
            return
        
        print(f"\nFound {len(jobs)} matching jobs:\n")
        
        for i, job in enumerate(jobs, 1):
            print(f"{i}. {job['title']}")
            print(f"   Company: {job['company']}")
            print(f"   Location: {job['location'] or 'Not specified'}")
            print(f"   Portal: {job['portal'].capitalize()}")
            print(f"   URL: {job['url'][:80]}...")
            print()
        
        conn.close()
        print('='*70 + "\n")
    
    def export_to_csv(self, filename: str = "jobs_export.csv", hours: int = 24):
        """Export recent jobs to CSV"""
        import csv
        
        conn = self.connect()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        cursor.execute("""
            SELECT 
                title, company, location, portal, salary, 
                url, scraped_at, posted_date
            FROM jobs 
            WHERE scraped_at > ?
            AND is_promoted = 0 AND is_sponsored = 0 AND is_reposted = 0
            ORDER BY scraped_at DESC
        """, (cutoff,))
        
        jobs = cursor.fetchall()
        
        if not jobs:
            print(f"⚠️  No jobs to export from last {hours} hours")
            conn.close()
            return
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Title', 'Company', 'Location', 'Portal', 'Salary', 'URL', 'Scraped At', 'Posted Date'])
            
            for job in jobs:
                writer.writerow([
                    job['title'], job['company'], job['location'], 
                    job['portal'], job['salary'] or '', job['url'], 
                    job['scraped_at'], job['posted_date'] or ''
                ])
        
        conn.close()
        print(f"✅ Exported {len(jobs)} jobs to {filename}")


def print_help():
    """Print usage help"""
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║                    JOB DATABASE VIEWER                            ║
╚═══════════════════════════════════════════════════════════════════╝

Usage: python view_database.py [command] [options]

Commands:

  stats                     Show database statistics
  
  recent [hours] [limit]    View recent jobs
                           Example: python view_database.py recent 6 20
                           Default: last 24 hours, 10 jobs
  
  search <keyword> [hours]  Search jobs by keyword
                           Example: python view_database.py search "Python" 168
                           Default: last 7 days
  
  export [hours] [filename] Export jobs to CSV
                           Example: python view_database.py export 24 my_jobs.csv
                           Default: last 24 hours, jobs_export.csv
  
  help                      Show this help message

Examples:

  # View statistics
  python view_database.py stats
  
  # View last 10 jobs from past hour
  python view_database.py recent 1 10
  
  # Search for "Machine Learning" jobs
  python view_database.py search "Machine Learning"
  
  # Export all jobs from last 7 days
  python view_database.py export 168 weekly_jobs.csv

═══════════════════════════════════════════════════════════════════
""")


def main():
    viewer = JobDatabaseViewer()
    
    if len(sys.argv) < 2:
        viewer.get_statistics()
        return
    
    command = sys.argv[1].lower()
    
    if command == "help" or command == "-h" or command == "--help":
        print_help()
    
    elif command == "stats":
        viewer.get_statistics()
    
    elif command == "recent":
        hours = int(sys.argv[2]) if len(sys.argv) > 2 else 24
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        viewer.view_recent_jobs(hours, limit)
    
    elif command == "search":
        if len(sys.argv) < 3:
            print("❌ Error: Please provide a search keyword")
            print("Example: python view_database.py search 'Machine Learning'")
            return
        keyword = sys.argv[2]
        hours = int(sys.argv[3]) if len(sys.argv) > 3 else 168
        viewer.search_jobs(keyword, hours)
    
    elif command == "export":
        hours = int(sys.argv[2]) if len(sys.argv) > 2 else 24
        filename = sys.argv[3] if len(sys.argv) > 3 else "jobs_export.csv"
        viewer.export_to_csv(filename, hours)
    
    else:
        print(f"❌ Unknown command: {command}")
        print("Run 'python view_database.py help' for usage information")


if __name__ == "__main__":
    main()
