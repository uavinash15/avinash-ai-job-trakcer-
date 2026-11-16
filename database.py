"""
Database management for job storage and tracking
"""
import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import config
import role_classifier as rc


class JobDatabase:
    def __init__(self, db_path: str = config.DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT UNIQUE NOT NULL,
                portal TEXT NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT,
                description TEXT,
                url TEXT NOT NULL,
                posted_date TEXT,
                scraped_at TEXT NOT NULL,
                salary TEXT,
                job_type TEXT,
                role_category TEXT,
                is_promoted BOOLEAN DEFAULT 0,
                is_sponsored BOOLEAN DEFAULT 0,
                is_reposted BOOLEAN DEFAULT 0,
                keywords TEXT,
                raw_data TEXT,
                hr_emails TEXT,
                resume_match_score INTEGER DEFAULT 0
            )
        """)
        
        # Add hr_emails column to existing table if it doesn't exist
        try:
            cursor.execute("ALTER TABLE jobs ADD COLUMN hr_emails TEXT")
        except sqlite3.OperationalError:
            pass
            
        # Add role_category column to existing table if it doesn't exist
        try:
            cursor.execute("ALTER TABLE jobs ADD COLUMN role_category TEXT")
        except sqlite3.OperationalError:
            pass
            
        # Add resume_match_score column to existing table if it doesn't exist
        try:
            cursor.execute("ALTER TABLE jobs ADD COLUMN resume_match_score INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_job_id ON jobs(job_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_portal ON jobs(portal)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_scraped_at ON jobs(scraped_at)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_role_category ON jobs(role_category)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_job_type ON jobs(job_type)
        """)
        
        conn.commit()
        conn.close()
    
    def add_job(self, job_data: Dict) -> bool:
        """Add a new job to the database with classification"""
        try:
            # Filter out senior roles based on title
            if hasattr(config, 'EXCLUDED_TITLE_KEYWORDS'):
                title_lower = job_data.get('title', '').lower()
                for keyword in config.EXCLUDED_TITLE_KEYWORDS:
                    # Pad with spaces to match whole words (except for prefixes like sr.)
                    if keyword == " sr " and keyword in f" {title_lower} ":
                        return False
                    elif keyword != " sr " and keyword in title_lower:
                        return False

            title = job_data.get('title', '')
            desc = job_data.get('description', '')
            raw_jt = job_data.get('job_type', '')
            job_type = raw_jt if raw_jt in ('Part-time', 'Full-time') else rc.classify_job_type(title, desc, raw_jt)
            role_category = job_data.get('role_category') or job_data.get('category') or rc.classify_role_category(title, desc)

            conn = sqlite3.connect(self.db_path, timeout=30.0)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO jobs (
                    job_id, portal, title, company, location, description,
                    url, posted_date, scraped_at, salary, job_type, role_category,
                    is_promoted, is_sponsored, is_reposted, keywords, raw_data, hr_emails, resume_match_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job_data['job_id'],
                job_data['portal'],
                job_data['title'],
                job_data['company'],
                job_data.get('location', ''),
                job_data.get('description', ''),
                job_data['url'],
                job_data.get('posted_date', ''),
                datetime.now().isoformat(),
                job_data.get('salary', ''),
                job_type,
                role_category,
                job_data.get('is_promoted', False),
                job_data.get('is_sponsored', False),
                job_data.get('is_reposted', False),
                json.dumps(job_data.get('keywords', [])),
                json.dumps(job_data.get('raw_data', {})),
                json.dumps(job_data.get('hr_emails', [])),
                job_data.get('resume_match_score', 0)
            ))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            # Job already exists
            return False
        except Exception as e:
            print(f"Error adding job to database: {e}")
            return False
    
    def job_exists(self, job_id: str) -> bool:
        """Check if a job already exists in the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM jobs WHERE job_id = ?", (job_id,))
        count = cursor.fetchone()[0]
        
        conn.close()
        return count > 0
    
    def get_recent_jobs(self, hours: int = 24, filter_promoted: bool = True, 
                        category: Optional[str] = None, job_type: Optional[str] = None) -> List[Dict]:
        """Get jobs scraped within the last N hours with optional category/job_type filters"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cutoff_time = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        query = "SELECT * FROM jobs WHERE scraped_at > ?"
        params = [cutoff_time]
        
        if filter_promoted:
            query += " AND is_promoted = 0 AND is_sponsored = 0 AND is_reposted = 0"
            
        if category:
            query += " AND role_category = ?"
            params.append(category)
            
        if job_type:
            query += " AND job_type = ?"
            params.append(job_type)
        
        query += " ORDER BY scraped_at DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        jobs = []
        for row in rows:
            job = dict(row)
            job['keywords'] = json.loads(job['keywords']) if job['keywords'] else []
            job['raw_data'] = json.loads(job['raw_data']) if job['raw_data'] else {}
            if 'hr_emails' in job:
                job['hr_emails'] = json.loads(job['hr_emails']) if job['hr_emails'] else []
            # Ensure role_category and job_type are set
            if not job.get('role_category'):
                job['role_category'] = rc.classify_role_category(job.get('title', ''), job.get('description', ''))
            if not job.get('job_type'):
                job['job_type'] = rc.classify_job_type(job.get('title', ''), job.get('description', ''))
            jobs.append(job)
        
        conn.close()
        return jobs
    
    def get_jobs_by_portal(self, portal: str, hours: int = 24,
                           category: Optional[str] = None, job_type: Optional[str] = None) -> List[Dict]:
        """Get jobs from a specific portal"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cutoff_time = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        query = """
            SELECT * FROM jobs 
            WHERE portal = ? AND scraped_at > ?
            AND is_promoted = 0 AND is_sponsored = 0 AND is_reposted = 0
        """
        params = [portal, cutoff_time]
        
        if category:
            query += " AND role_category = ?"
            params.append(category)
            
        if job_type:
            query += " AND job_type = ?"
            params.append(job_type)
            
        query += " ORDER BY scraped_at DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        jobs = []
        for row in rows:
            job = dict(row)
            job['keywords'] = json.loads(job['keywords']) if job['keywords'] else []
            job['raw_data'] = json.loads(job['raw_data']) if job['raw_data'] else {}
            if 'hr_emails' in job:
                job['hr_emails'] = json.loads(job['hr_emails']) if job['hr_emails'] else []
            if not job.get('role_category'):
                job['role_category'] = rc.classify_role_category(job.get('title', ''), job.get('description', ''))
            if not job.get('job_type'):
                job['job_type'] = rc.classify_job_type(job.get('title', ''), job.get('description', ''))
            jobs.append(job)
        
        conn.close()
        return jobs
    
    def get_statistics(self) -> Dict:
        """Get database statistics including category & job_type breakdowns"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total jobs
        cursor.execute("SELECT COUNT(*) FROM jobs")
        stats['total_jobs'] = cursor.fetchone()[0]
        
        # Jobs in last 24 hours
        cutoff_time = (datetime.now() - timedelta(hours=24)).isoformat()
        cursor.execute("SELECT COUNT(*) FROM jobs WHERE scraped_at > ?", (cutoff_time,))
        stats['jobs_last_24h'] = cursor.fetchone()[0]
        
        # Fresh jobs (non-promoted)
        cursor.execute("""
            SELECT COUNT(*) FROM jobs 
            WHERE scraped_at > ? 
            AND is_promoted = 0 AND is_sponsored = 0 AND is_reposted = 0
        """, (cutoff_time,))
        stats['fresh_jobs_24h'] = cursor.fetchone()[0]
        
        # Jobs by portal
        cursor.execute("""
            SELECT portal, COUNT(*) as count 
            FROM jobs 
            WHERE scraped_at > ?
            GROUP BY portal
        """, (cutoff_time,))
        stats['by_portal'] = {row[0]: row[1] for row in cursor.fetchall()}

        # Jobs by role category
        cursor.execute("""
            SELECT COALESCE(role_category, 'Technical') as cat, COUNT(*) as count
            FROM jobs
            GROUP BY role_category
        """)
        stats['by_category'] = {row[0]: row[1] for row in cursor.fetchall()}

        # Jobs by job type (Part-time vs Full-time)
        cursor.execute("""
            SELECT COALESCE(job_type, 'Full-time') as jt, COUNT(*) as count
            FROM jobs
            GROUP BY job_type
        """)
        stats['by_job_type'] = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        return stats
    
    def cleanup_old_jobs(self, days: int = 7):
        """Remove jobs older than N days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = (datetime.now() - timedelta(days=days)).isoformat()
        cursor.execute("DELETE FROM jobs WHERE scraped_at < ?", (cutoff_time,))
        deleted = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return deleted
