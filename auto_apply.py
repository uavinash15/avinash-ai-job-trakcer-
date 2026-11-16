import sqlite3
import json
import time
from email_sender import send_email

# The exact path to your honest, default resume
DEFAULT_RESUME_PATH = r"E:\Avinash\ai_job_tracker_setup\tailored_resumes\defaut resume\Usurupati Avinash Resume.pdf"

def setup_database():
    """Ensure the email_sent column exists so we don't spam the same recruiter."""
    conn = sqlite3.connect(r"E:\Avinash\ai_job_tracker_setup\jobs.db", timeout=30.0)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE jobs ADD COLUMN email_sent INTEGER DEFAULT 0")
        conn.commit()
    except sqlite3.OperationalError:
        pass # Column already exists
    conn.close()

def run_auto_apply():
    setup_database()
    
    conn = sqlite3.connect(r"E:\Avinash\ai_job_tracker_setup\jobs.db", timeout=30.0)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Find all jobs that have HR emails, haven't been emailed yet, and aren't promoted garbage
    cursor.execute("""
        SELECT * FROM jobs 
        WHERE hr_emails != '[]' 
        AND hr_emails IS NOT NULL
        AND email_sent = 0 
        AND is_promoted = 0
    """)
    
    jobs_to_email = cursor.fetchall()
    
    if not jobs_to_email:
        print("No new jobs with HR emails to send today.")
        conn.close()
        return

    print(f"Found {len(jobs_to_email)} recruiters to cold-email. Starting automation...")

    success_count = 0
    for job in jobs_to_email:
        try:
            emails = json.loads(job['hr_emails'])
            if not emails:
                continue
                
            target_email = emails[0].strip()
            
            # Absolute barrier against generic fake mailboxes
            generic_prefixes = ('careers@', 'jobs@', 'recruitment@', 'hiring@', 'talent@', 'hr@', 'info@', 'contact@')
            if any(target_email.lower().startswith(p) for p in generic_prefixes):
                cursor.execute("UPDATE jobs SET email_sent = 1 WHERE job_id = ?", (job['job_id'],))
                conn.commit()
                continue
                
            title = job['title']
            company = job['company']
            
            # Construct the Draft
            draft = {
                'to': target_email,
                'subject': f"Application for {title} - Usurupati Avinash (Data Scientist | AI Engineer)",
                'body': f"""Dear Hiring Team at {company},

I hope this email finds you well.

I am writing to express my strong interest in the {title} position at {company}. With over 2 years of experience as an AI Engineer and Data Scientist, and a solid background in Machine Learning, NLP, and Python, I am confident in my ability to contribute effectively to your team's goals. 

During my tenure at Cognizant, I successfully built and optimized an ML pipeline that reduced processing time by 40%, and I have hands-on experience building and deploying AI models for real-world impact.

I have attached my resume for your review, which details my projects and experience. I would love the opportunity to discuss how my background aligns with your needs at {company}.

Thank you for your time and consideration.

Best regards,

Usurupati Avinash
Mobile: +91 8309948393
LinkedIn: https://www.linkedin.com/in/uavinash15
GitHub: https://github.com/uavinash15
Portfolio: https://uavinash15.vercel.app/"""
            }
            
            print(f"Sending email to {target_email} at {company}...")
            
            # Send it!
            if send_email(draft, DEFAULT_RESUME_PATH):
                # Mark as sent in DB so we never double-email them
                cursor.execute("UPDATE jobs SET email_sent = 1 WHERE job_id = ?", (job['job_id'],))
                conn.commit()
                success_count += 1
                print(f"  -> SUCCESS! Email sent to {company}.")
            else:
                print(f"  -> FAILED to send to {company}.")
            
            # Wait 30 seconds between emails to avoid getting flagged as spam by Google/Microsoft
            time.sleep(30)
            
        except Exception as e:
            print(f"Error processing job {job['company']}: {e}")

    conn.close()
    print(f"\nFinished! Successfully sent {success_count} cold emails.")

if __name__ == "__main__":
    run_auto_apply()