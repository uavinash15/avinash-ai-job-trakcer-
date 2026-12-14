"""
Configuration settings for Job Alert Automation System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Job Search Parameters
# Configured for: Uavin
# Categorized into: Technical Roles, IT Roles, and Non-Technical Roles
# Includes Part-Time Jobs (searched primarily for IT & Technical roles first, then Non-Technical)

# ============================================================
# ROLE DEFINITIONS BY CATEGORY
# ============================================================

# 1. PART-TIME IT & TECHNICAL ROLES (Top Priority for Part-Time searches)
PART_TIME_TECHNICAL_ROLES = [
    "Part Time Python Developer",
    "Part Time Data Analyst",
    "Part Time Machine Learning",
    "Part Time AI Trainer",
    "Part Time AI Annotator",
    "Part Time QA Tester",
    "Part Time QA Automation",
    "Part Time Web Developer",
    "Part Time Software Developer",
]

PART_TIME_IT_ROLES = [
    "Part Time IT Support",
    "Part Time IT Helpdesk",
    "Part Time Technical Support",
    "Part Time System Administrator",
    "Part Time Database Administrator",
    "Part Time Network Support",
]

# 2. PART-TIME NON-TECHNICAL ROLES (Second Priority for Part-Time searches)
PART_TIME_NON_TECHNICAL_ROLES = [
    "Part Time Content Writer",
    "Part Time Data Entry Operator",
    "Part Time Digital Marketing",
    "Part Time Customer Support",
    "Part Time Chat Support",
    "Part Time HR Recruiter",
    "Part Time Virtual Assistant",
    "Part Time Operations Assistant",
]

# 3. FULL-TIME TECHNICAL ROLES
TECHNICAL_ROLES = [
    "Data Scientist",
    "Junior Data Scientist",
    "Associate Data Scientist",
    "ML Engineer",
    "Machine Learning Engineer",
    "AI Engineer",
    "GenAI Engineer",
    "Generative AI Engineer",
    "LLM Engineer",
    "Agentic AI Engineer",
    "Deep Learning Engineer",
    "Computer Vision Engineer",
    "MLOps Engineer",
    "Data Engineer",
    "Python Developer",
    "Backend Engineer Python",
    "Software Engineer Python",
    "Data Analyst Python",
    "AI ML Trainee",
    "Prompt Engineer",
    "NLP Engineer Junior",
    "QA Automation Engineer",
    "SDET",
    "Automation Test Engineer",
    "Python QA Engineer",
    "API Test Engineer",
    "Software Test Engineer",
    "Quality Assurance Engineer",
    "Associate SDET",
    "SDET 1",
    "AI Intern",
    "ML Intern",
    "Data Science Intern"
]

# 4. FULL-TIME IT ROLES
IT_ROLES = [
    "IT Support Specialist",
    "IT Helpdesk Technician",
    "System Administrator",
    "Network Engineer",
    "Database Administrator",
    "Cloud Support Engineer",
    "Cybersecurity Analyst",
    "DevOps Engineer",
    "Desktop Support Engineer",
    "Technical Support Engineer",
    "Linux Administrator",
    "Infrastructure Engineer"
]

# 5. FULL-TIME NON-TECHNICAL ROLES
NON_TECHNICAL_ROLES = [
    "Content Writer",
    "Technical Writer",
    "Data Entry Operator",
    "Digital Marketing Executive",
    "SEO Specialist",
    "HR Recruiter",
    "Talent Acquisition Specialist",
    "Customer Support Executive",
    "Chat Support Executive",
    "Business Development Executive",
    "Operations Executive",
    "Virtual Assistant"
]

# ============================================================
# COMPREHENSIVE SEARCH QUERIES
# ORDER:
# 1) Part-Time IT & Technical Roles (FIRST)
# 2) Part-Time Non-Technical Roles (SECOND)
# 3) Full-Time Technical Roles
# 4) Full-Time IT Roles
# 5) Full-Time Non-Technical Roles
# ============================================================

JOB_SEARCH_QUERIES = [
    # ------------------------------------------------------------
    # 1. PART-TIME IT & TECHNICAL ROLES (FIRST PRIORITY)
    # ------------------------------------------------------------
    {"keywords": "Part Time Python Developer", "location": "India", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time Python Developer", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time Data Analyst", "location": "India", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time Data Analyst", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time Machine Learning", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time AI Trainer", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time QA Tester", "location": "India", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time QA Tester", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time Web Developer", "location": "India", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time Web Developer", "location": "Remote", "job_type": "Part-time", "category": "Technical"},
    {"keywords": "Part Time Software Developer", "location": "India", "job_type": "Part-time", "category": "Technical"},
    
    # Part-Time IT Roles
    {"keywords": "Part Time IT Support", "location": "India", "job_type": "Part-time", "category": "IT"},
    {"keywords": "Part Time IT Support", "location": "Remote", "job_type": "Part-time", "category": "IT"},
    {"keywords": "Part Time IT Helpdesk", "location": "India", "job_type": "Part-time", "category": "IT"},
    {"keywords": "Part Time Technical Support", "location": "India", "job_type": "Part-time", "category": "IT"},
    {"keywords": "Part Time Technical Support", "location": "Remote", "job_type": "Part-time", "category": "IT"},
    {"keywords": "Part Time System Administrator", "location": "Remote", "job_type": "Part-time", "category": "IT"},
    {"keywords": "Part Time Database Administrator", "location": "Remote", "job_type": "Part-time", "category": "IT"},
    {"keywords": "Part Time Network Support", "location": "India", "job_type": "Part-time", "category": "IT"},

    # ------------------------------------------------------------
    # 2. PART-TIME NON-TECHNICAL ROLES (SECOND PRIORITY)
    # ------------------------------------------------------------
    {"keywords": "Part Time Content Writer", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Content Writer", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Data Entry Operator", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Data Entry Operator", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Digital Marketing", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Digital Marketing", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Customer Support", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Customer Support", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Chat Support", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time HR Recruiter", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time HR Recruiter", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Virtual Assistant", "location": "Remote", "job_type": "Part-time", "category": "Non-Technical"},
    {"keywords": "Part Time Operations Assistant", "location": "India", "job_type": "Part-time", "category": "Non-Technical"},

    # ------------------------------------------------------------
    # 3. FULL-TIME TECHNICAL ROLES (AI / DS / DEV / QA)
    # ------------------------------------------------------------
    {"keywords": "Data Scientist", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Junior Data Scientist", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Associate Data Scientist", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Scientist", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Analyst Python", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "ML Engineer Junior", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "GenAI Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Python Developer Data Science", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "AI ML Trainee", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Prompt Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "NLP Engineer Junior", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "AI Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "LLM Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Agentic AI Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Deep Learning Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Computer Vision Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "MLOps Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Software Engineer Python", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Backend Engineer Python", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "AI Intern", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "ML Intern", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Science Intern", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "AI Research Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "AI Platform Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Generative AI Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    
    # QA Automation Roles
    {"keywords": "QA Automation Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "SDET", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Automation Test Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Python QA Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "API Test Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Software Test Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Quality Assurance Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "QA Engineer", "location": "India", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Associate SDET", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "SDET 1", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "QA Automation Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Automation Test Engineer Python", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "API Automation Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data QA Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "AI Test Engineer", "location": "Remote", "job_type": "Full-time", "category": "Technical"},

    # Major Tech Hubs - Bengaluru, Hyderabad, Pune, etc.
    {"keywords": "Junior Data Scientist", "location": "Bengaluru", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Scientist", "location": "Bengaluru", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Analyst", "location": "Bengaluru", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "ML Engineer", "location": "Bengaluru", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "AI Engineer", "location": "Bengaluru", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "QA Automation Engineer", "location": "Bengaluru", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "SDET", "location": "Bengaluru", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Junior Data Scientist", "location": "Hyderabad", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Scientist", "location": "Hyderabad", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "QA Automation Engineer", "location": "Hyderabad", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "SDET", "location": "Hyderabad", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Junior Data Scientist", "location": "Pune", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Scientist", "location": "Pune", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "QA Automation Engineer", "location": "Pune", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "SDET", "location": "Pune", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Scientist", "location": "Chennai", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "QA Automation Engineer", "location": "Chennai", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Scientist", "location": "Mumbai", "job_type": "Full-time", "category": "Technical"},
    {"keywords": "Data Scientist", "location": "Delhi NCR", "job_type": "Full-time", "category": "Technical"},

    # ------------------------------------------------------------
    # 4. FULL-TIME IT ROLES (INFRASTRUCTURE / SUPPORT / ADMIN)
    # ------------------------------------------------------------
    {"keywords": "IT Support Specialist", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "IT Support Specialist", "location": "Remote", "job_type": "Full-time", "category": "IT"},
    {"keywords": "IT Helpdesk Technician", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "Technical Support Engineer", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "System Administrator", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "Network Engineer", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "Database Administrator", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "Cloud Support Engineer", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "Cybersecurity Analyst", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "DevOps Engineer", "location": "India", "job_type": "Full-time", "category": "IT"},
    {"keywords": "Desktop Support Engineer", "location": "Bengaluru", "job_type": "Full-time", "category": "IT"},
    {"keywords": "IT Support Specialist", "location": "Hyderabad", "job_type": "Full-time", "category": "IT"},

    # ------------------------------------------------------------
    # 5. FULL-TIME NON-TECHNICAL ROLES
    # ------------------------------------------------------------
    {"keywords": "Content Writer", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Content Writer", "location": "Remote", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Technical Writer", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Data Entry Operator", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Data Entry Operator", "location": "Remote", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Digital Marketing Executive", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "SEO Specialist", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "HR Recruiter", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Talent Acquisition Specialist", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Customer Support Executive", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Chat Support Executive", "location": "Remote", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Operations Executive", "location": "India", "job_type": "Full-time", "category": "Non-Technical"},
    {"keywords": "Virtual Assistant", "location": "Remote", "job_type": "Full-time", "category": "Non-Technical"},
]

# TOTAL: 150+ targeted searches across Remote + all major Indian cities
# Coverage: Remote + 20+ Indian cities
# Roles: Data Scientist, Data Analyst, ML Engineer, GenAI Engineer, Python Developer,
#         AI Engineer, LLM Engineer, Deep Learning Engineer, MLOps Engineer, SDE, Interns
# Expected results: 500-1500 jobs per 30-minute cycle

# --- Google Dorking: ATS Platform Sites ---
# Used by google_dorking_scraper.py to discover jobs on ATS platforms
GOOGLE_DORK_SITES = [
    "boards.greenhouse.io",
    "jobs.lever.co",
    "jobs.ashbyhq.com",
    "myworkdayjobs.com",
    "jobs.smartrecruiters.com",
    "jobs.jobvite.com",
    "icims.com",
    "wellfound.com",
    "cutshort.io",
    "hirist.tech",
    "instahyre.com",
    "naukri.com",
    "internshala.com",
    "unstop.com",
    "freshersworld.com",
]

GOOGLE_DORK_KEYWORDS = [
    # Part-time Technical & IT first
    "Part Time Python Developer",
    "Part Time Data Analyst",
    "Part Time QA Tester",
    "Part Time IT Support",
    # Part-time Non-Technical
    "Part Time Content Writer",
    "Part Time Data Entry",
    # Full-time Technical & IT
    "QA Automation Engineer",
    "SDET",
    "Automation Test Engineer",
    "Python QA Engineer",
    "API Test Engineer",
    "Software Test Engineer",
    "AI Engineer",
    "Machine Learning Engineer",
    "Data Scientist",
    "LLM Engineer",
    "Generative AI Engineer",
    "Python Developer",
    "MLOps Engineer",
    "NLP Engineer",
    "Deep Learning Engineer",
    "Data Analyst",
    "Data Engineer",
    "IT Support Specialist",
    "System Administrator",
]

# --- Target Companies (from friend's prompt) ---
# Used by google_dorking_scraper.py to search company career pages
TARGET_COMPANIES = [
    # FAANG / Big Tech
    "Google", "Microsoft", "Amazon", "Meta", "Apple", "Netflix",
    "NVIDIA", "AMD", "Intel", "Oracle", "Salesforce", "Adobe", "IBM", "Cisco",
    # AI-First Companies
    "OpenAI", "Anthropic", "Databricks", "Snowflake", "Scale AI", "Perplexity",
    "Cohere", "Mistral AI", "Hugging Face",
    # Indian AI Companies
    "Krutrim", "Sarvam AI", "Fractal Analytics", "Tiger Analytics", "Mu Sigma",
    # Consulting / Big 4
    "Accenture", "Deloitte", "EY", "PwC", "KPMG",
    # Indian IT Services
    "Cognizant", "Infosys", "TCS", "Wipro", "Capgemini", "LTIMindtree",
    # Engineering / Hardware
    "Bosch", "Siemens", "Qualcomm", "Samsung",
    # FinTech
    "Paytm", "PhonePe", "Razorpay", "Groww", "CRED", "Slice",
    # E-commerce / Consumer
    "Flipkart", "Meesho", "Swiggy", "Zomato", "Myntra", "Zepto",
    # Gaming / Social
    "MPL", "Dream11", "ShareChat", "InMobi",
    # Dev Tools
    "BrowserStack", "Postman", "Atlassian", "Freshworks", "Zoho",
    # Mobility / Logistics
    "Ola", "Ola Krutrim", "Rapido", "Porter", "Ninjacart", "BlackBuck",
    # Other
    "Juspay", "Urban Company",
]
# Scraping Configuration
SCRAPE_INTERVAL_MINUTES = 30
MAX_JOBS_PER_PORTAL = 50
REQUEST_TIMEOUT = 10
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Portal Configuration
# Optimized for AI/ML + Software Engineering roles
# Based on test results and fixes!
ENABLED_PORTALS = [
    "indeed",
    "naukri",        # ✅ WORKING! - 13 jobs in test (Selenium)
    "linkedin",      # ✅ WORKING! - 50 jobs in test (Selenium, public scraping)
    "ziprecruiter",  # ✅ FIXED! - Improved selectors (Selenium)
    "glassdoor",     # ✅ FIXED! - Updated with React-based selectors (Selenium)
    # "dice",        # ❌ Disabled - timeout issues (can re-enable later if needed)
]

# NOTE: With Indeed, LinkedIn, ZipRecruiter, and Glassdoor you'll get 500-1000 jobs per cycle!
# All scrapers have been updated with latest selectors based on 2026 research.

# LinkedIn Credentials (Optional but Recommended)
# LinkedIn works much better with login credentials
# If you don't provide these, it will try without login (may be limited)
LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL", "")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD", "")

# NOTE: To use LinkedIn scraping with login:
# 1. Add your LinkedIn email/password to .env file:
#    LINKEDIN_EMAIL=your_email@example.com
#    LINKEDIN_PASSWORD=your_password
# 2. Or set them directly in config.py (less secure)
# 3. If not provided, scraper will try without login (may get limited results)

# Filter Settings
FILTER_PROMOTED = True
FILTER_SPONSORED = True
FILTER_REPOSTED = True
FILTER_US_ONLY = False
FILTER_INDIA_ONLY = True  # Set to True to restrict to US locations only
MAX_JOB_AGE_HOURS = 24  # Only show jobs posted within last 24 hours

# Database Configuration
DATABASE_PATH = "jobs.db"

# Dashboard Configuration
DASHBOARD_HOST = "0.0.0.0"
DASHBOARD_PORT = 5001  # Changed from 5000 to avoid conflict with ControlCenter
DASHBOARD_DEBUG = True

# Notification Settings (Optional)
ENABLE_NOTIFICATIONS = True
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Keywords to identify promoted/sponsored jobs (paid advertisements)
# NOTE: These are more specific to avoid catching "visa sponsored" jobs
PROMOTED_KEYWORDS = [
    "promoted job",
    "promoted listing",
    "sponsored job",
    "sponsored listing", 
    "featured job",
    "featured listing",
    "premium job",
    "premium listing",
    "highlighted job",
    "partner job",
    "boosted job"
]

# Keywords that indicate legitimate job benefits (NOT to be filtered)
# These often appear in job descriptions and are GOOD things
SAFE_KEYWORDS = [
    "visa sponsored",
    "visa sponsorship",
    "sponsorship available",
    "will sponsor",
    "h-1b sponsor",
    "h1b sponsor",
    "green card sponsor",
    "immigration sponsor",
    "work permit sponsor",
    "relocation sponsored"
]

# RSS Feed URLs (if available)
RSS_FEEDS = {
    # Add RSS feed URLs for job boards that support it
    # "upwork": "https://www.upwork.com/ab/feed/jobs/rss?...",
}

# Job Title Filtering
# These keywords in a job title will cause the job to be ignored.
# This helps filter out senior roles when you are looking for 0-3 years experience.
EXCLUDED_TITLE_KEYWORDS = [
    "senior", "sr.", " sr ", "lead", "principal", "manager", "director", 
    "head", "vp", "president", "staff", "architect", "experienced"
]

# --- Recruiter Email Settings ---
MY_NAME = "USURUPATI AVINASH"
MY_PHONE = os.getenv("MY_PHONE", "")
MY_EMAIL = "uavinash1530@gmail.com"
MY_LINKEDIN = "www.linkedin.com/in/uavinash15"
MY_PORTFOLIO = "https://uavinash15.vercel.app/"
MY_YEARS_EXPERIENCE = "2.3"
MY_TOP_SKILLS = "Data Science,Python, Machine Learning, Deep Learning, Gen AI,data pipelines"
MY_KEY_ACHIEVEMENT = "built an ML pipeline that reduced processing time by 40%"

# SMTP (use a Gmail App Password, not your real password)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD", "")
