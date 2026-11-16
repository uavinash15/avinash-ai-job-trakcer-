"""
For each recent job, try to find a recruiter contact and draft an
outreach email. Nothing is sent automatically - you review each draft
in the terminal and confirm before sending.
"""
import os
from database import JobDatabase
from recruiter_finder import find_recruiter_contact
from email_drafter import draft_email
from email_sender import send_email

# Updated path based on your exact file
RESUME_PATH = r"E:\Avinash\Avinash Resumes\01102026\Usurupati Avinash Resume.pdf"  


def main():
    if not os.path.exists(RESUME_PATH):
        print(f"ERROR: Resume not found at {RESUME_PATH}")
        print("Please check the filename inside E:\\Avinash\\Avinash Resumes\\01102026\\ and update RESUME_PATH.")
        return

    db = JobDatabase()
    jobs = db.get_recent_jobs(hours=24, filter_promoted=True)

    print(f"Scanning {len(jobs)} recent jobs for recruiter emails...")
    
    for job in jobs:
        contact = find_recruiter_contact(job)
        if not contact:
            print(f"[SKIP] No contact found for {job['title']} at {job['company']}")
            continue

        draft = draft_email(job, contact)

        print("\n" + "="*60)
        print(f"TO: {draft['to']}  (source: {draft['source']})")
        print(f"SUBJECT: {draft['subject']}")
        print(f"\n{draft['body']}")
        print("="*60)

        choice = input("Send this email? (y/n/skip all): ").strip().lower()
        if choice == 'y':
            success = send_email(draft, RESUME_PATH)
            print("Sent successfully!" if success else "Failed to send.")
        elif choice == 'skip all':
            break
        else:
            print("Skipped.")


if __name__ == '__main__':
    main()
