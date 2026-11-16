"""
Referral Message and Email Generator
Generates tailored referral messages/emails customized for:
- SRKR Engineering College Alumni
- Cognizant Ex-Colleagues / Network
- ExcelR / AI Variant Mentors & Peers
- Friends & General LinkedIn Connections
- Recruiters & Hiring Managers
"""

import sqlite3
from typing import Dict, Optional

DB_PATH = r"E:\Avinash\ai_job_tracker_setup\jobs.db"

CANDIDATE_PROFILE = {
    "name": "Usurupati Avinash",
    "role": "Data Scientist / AI Engineer",
    "experience": "2+ years of industry experience at Cognizant building ML pipelines (reduced processing time by 40%) and developing NLP & Generative AI solutions",
    "skills": "Python, Machine Learning, Generative AI (LLMs, RAG, Prompt Engineering), NLP, SQL, FastAPI",
    "phone": "+91 8309948393",
    "email": "uavinash1530@gmail.com",
    "portfolio": "https://uavinash15.vercel.app/",
    "linkedin": "https://www.linkedin.com/in/uavinash15",
    "github": "https://github.com/uavinash15",
    "college": "SRKR Engineering College",
    "ex_company": "Cognizant"
}

def generate_referral_kit(job: Dict) -> Dict[str, str]:
    title = job.get('title', 'AI Engineer')
    company = job.get('company', 'Target Company')
    job_id = job.get('job_id', '')
    url = job.get('url', '')
    
    # 1. SRKR Engineering College Alumni
    srkr_msg = f"""Subject: Hello from an SRKR junior — Referral request for {title} at {company}

Dear Senior / Alumnus,

Greetings! I hope you are doing well.

I am reaching out as a fellow junior from SRKR Engineering College. It is really inspiring to see an alumnus from our college excelling at {company}.

I noticed an active opening at {company} that aligns closely with my technical background:
• Role: {title}
• Job ID / Link: {url}

A quick overview of my experience:
• 2+ years of industry experience as a Data Scientist & AI Engineer at Cognizant.
• Core expertise: Python, Machine Learning, Generative AI / LLMs (RAG, FAISS), NLP, and SQL.
• Portfolio & Projects: {CANDIDATE_PROFILE['portfolio']} | GitHub: {CANDIDATE_PROFILE['github']}

Would you be open to referring my profile internally for this role? I have tailored my resume specifically for this position and would be grateful to share the PDF with you.

Thank you so much for your time and guidance!

Warm regards,
{CANDIDATE_PROFILE['name']}
SRKR Engineering College Alumnus / Junior
Phone: {CANDIDATE_PROFILE['phone']}
LinkedIn: {CANDIDATE_PROFILE['linkedin']}"""

    # 2. Cognizant Alumni / Ex-Colleagues
    cognizant_msg = f"""Subject: Hi from ex-Cognizant — Referral request for {title} at {company}

Hi [Name],

I hope you are doing great!

I am reaching out as a fellow ex-Cognizant colleague. I saw that you are working at {company} and wanted to check in.

I am actively exploring opportunities and came across this opening that fits my skill set:
• Role: {title}
• Job ID: {job_id}
• URL: {url}

As a refresher on my profile:
• 2+ years at Cognizant where I built and optimized production ML pipelines (cutting processing time by 40%).
• Strong hands-on work with Generative AI / LLMs, NLP, Python, and SQL.
• Portfolio: {CANDIDATE_PROFILE['portfolio']}

Could you kindly submit an internal referral for me for this position? I have already customized my resume for {company} and can send over the PDF right away.

I truly appreciate any support or advice!

Best regards,
{CANDIDATE_PROFILE['name']}
Phone: {CANDIDATE_PROFILE['phone']}
LinkedIn: {CANDIDATE_PROFILE['linkedin']}"""

    # 3. ExcelR / AI Variant Mentors & Peers
    excelr_msg = f"""Subject: Referral inquiry for {title} at {company} — {CANDIDATE_PROFILE['name']}

Hi [Name / Mentor],

Hope you are having a wonderful week!

I am reaching out from our ExcelR / AI Variant network. I came across an exciting {title} position at {company} and noticed you are connected to the organization / space.

• Role: {title}
• Job Link: {url} (ID: {job_id})

My background:
• 2+ years experience in Data Science & AI Engineering (ex-Cognizant).
• Proficient in Machine Learning, Generative AI (LLMs, RAG pipelines), NLP, and Python.
• Live Portfolio: {CANDIDATE_PROFILE['portfolio']}

If you have connections at {company} or if you are open to referring me internally, would you be willing to support my application? I have attached/prepared a tailored resume for this opening.

Thank you so much for your continuous guidance and support!

Warm regards,
{CANDIDATE_PROFILE['name']}
Phone: {CANDIDATE_PROFILE['phone']}"""

    # 4. General LinkedIn Connection / Friend
    linkedin_msg = f"""Hi [First Name],

Hope you're having a great week!

I saw that {company} is hiring for a {title} (Job Link: {url}). Since my background is in Data Science & AI Engineering (2+ years at Cognizant working on ML, LLMs/GenAI, and Python), I felt this role is a strong match for my skills.

Would you be open to putting in a quick employee referral for me? 

Here are the details to make it super easy:
- Role: {title}
- Job ID: {job_id}
- Portfolio: {CANDIDATE_PROFILE['portfolio']}
- Resume: Attached / Ready to share

Happy to share any additional details. Thanks a lot for your help!

Best,
{CANDIDATE_PROFILE['name']}
{CANDIDATE_PROFILE['phone']}"""

    # 5. Direct Recruiter / Hiring Manager InMail / Email
    recruiter_msg = f"""Subject: Application: {title} - {CANDIDATE_PROFILE['name']} (2+ YOE AI/Data Science, ex-Cognizant)

Dear Hiring Team at {company},

I hope this message finds you well.

I am writing to express my enthusiastic interest in the {title} position at {company} (Req ID: {job_id} / {url}). 

With 2+ years of experience as a Data Scientist & AI Engineer at Cognizant, I have:
- Developed and deployed end-to-end Machine Learning and NLP models in production.
- Optimized ML data processing pipelines, reducing computation time by 40%.
- Built Generative AI & LLM applications utilizing RAG, vector databases, and prompt engineering.

You can explore my projects and interactive applications here: {CANDIDATE_PROFILE['portfolio']}

I would welcome the opportunity to discuss how my technical skills and experience can bring value to the team at {company}. My tailored resume is attached for your review.

Thank you for your time and consideration.

Sincerely,
{CANDIDATE_PROFILE['name']}
Phone: {CANDIDATE_PROFILE['phone']}
LinkedIn: {CANDIDATE_PROFILE['linkedin']}
GitHub: {CANDIDATE_PROFILE['github']}"""

    return {
        "srkr": srkr_msg,
        "cognizant": cognizant_msg,
        "excelr": excelr_msg,
        "linkedin_friend": linkedin_msg,
        "recruiter": recruiter_msg
    }

def print_referral_kit_console(job: Dict):
    kit = generate_referral_kit(job)
    print("\n" + "="*80)
    print(f"[REFERRAL & COLD OUTREACH KIT] {job.get('company')} - {job.get('title')}")
    print("="*80)
    
    print("\n[OPTION 1: SRKR ENGINEERING COLLEGE ALUMNI]")
    print("-"*80)
    print(kit['srkr'])
    
    print("\n[OPTION 2: EX-COGNIZANT COLLEAGUE]")
    print("-"*80)
    print(kit['cognizant'])
    
    print("\n[OPTION 3: EXCELR / AI VARIANT NETWORK]")
    print("-"*80)
    print(kit['excelr'])
    
    print("\n[OPTION 4: LINKEDIN CONNECTION / FRIEND (QUICK REFERRAL)]")
    print("-"*80)
    print(kit['linkedin_friend'])
    
    print("\n[OPTION 5: DIRECT RECRUITER / HIRING MANAGER]")
    print("-"*80)
    print(kit['recruiter'])
    print("="*80 + "\n")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate Referral Messages for a Job ID")
    parser.add_argument("job_id", help="Job ID from jobs.db")
    args = parser.parse_args()
    
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (args.job_id,))
    job_row = cursor.fetchone()
    conn.close()
    
    if job_row:
        print_referral_kit_console(dict(job_row))
    else:
        print(f"Job ID {args.job_id} not found in database.")
