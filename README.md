# 🚀 Real-Time Job Alert System

**Automated job scraper with 30-minute updates from multiple portals**

Scrapes Indeed, LinkedIn, Glassdoor, and ZipRecruiter for AI/ML, Data Science, and Software Engineering roles with real-time dashboard and notifications.

---

## ✨ Features

- ✅ **4 Major Job Portals**: Indeed, LinkedIn, Glassdoor, ZipRecruiter
- ✅ **Real-Time Updates**: Every 30 minutes automatically
- ✅ **70+ Targeted Searches**: Remote + major Indian AI/ML hiring cities
- ✅ **Smart Filtering**: Removes promoted, sponsored, and duplicate jobs
- ✅ **Beautiful Dashboard**: Web interface at http://localhost:5000
- ✅ **Duplicate Detection**: SQLite database with job tracking
- ✅ **Notifications**: Discord, Slack, Telegram integration (optional)
- ✅ **Anti-Detection**: Selenium with stealth mode, random delays

---

## 🎯 Target Profile

Configured for: **Senior AI/ML Engineer + Full-Stack Developer**
- AI/ML Engineer, Machine Learning Engineer, LLM Engineer
- MLOps Engineer, Data Scientist, Applied Scientist
- Full-Stack AI Developer, Senior Software Engineer
- Backend Python/AI Engineer

---

## 📊 Performance

- **500-1000 jobs** per 30-minute cycle
- **200-400 unique jobs** after deduplication
- **4 working portals** (80% success rate)
- **70+ searches** across Remote + 23 cities

---

## 🚀 How to Run

### Prerequisites

- Python 3.9+
- Google Chrome installed
- Terminal / Command Prompt

---

### Step 1 — Clone the Repository

```bash
git clone https://github.com/devieswar/ai-job-tracker.git
cd ai-job-tracker
```

### Step 2 — Create a Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure Your Searches

Edit `config.py` to customize:
- Job search keywords and target locations
- LinkedIn credentials (optional, for better results)
- Notification webhooks (Discord, Slack, Telegram)

Or copy the env template and fill in your values:

```bash
cp env_template.txt .env
# Edit .env with your credentials
```

### Step 5 — Test the Scrapers

Run a quick sanity check before launching the full system:

```bash
python test_fixed_scrapers.py
```

Expected output: **20–40 jobs** from ZipRecruiter and Glassdoor.

If you want to verify startup without scraping:

```bash
python test_startup.py
```

### Step 6 — Launch the System

```bash
python main_selenium.py
```

This starts:
- The scraping scheduler (every 30 minutes)
- The Flask web dashboard on port 5000

### Step 7 — Open the Dashboard

Open your browser and go to:

```
http://localhost:5000
```

> ⏳ Wait **5–10 minutes** for the first scraping cycle to complete before jobs appear.

---

### Dashboard Only (No Scraping)

If you already have jobs in the database and just want the UI:

```bash
python test_dashboard_only.py
```

### View Raw Database

```bash
python view_database.py
```

---

## 📁 Project Structure

```
Automation/
├── main_selenium.py           # Main entry point
├── config.py                  # Configuration (searches, portals, credentials)
├── database.py                # SQLite database operations
├── scheduler_selenium.py      # Scraping scheduler (30-min cycles)
├── dashboard.py               # Web dashboard (Flask)
├── notifications.py           # Discord/Slack/Telegram alerts
├── requirements.txt           # Python dependencies
├── scrapers/
│   ├── selenium_base.py       # Base Selenium scraper with anti-detection
│   ├── indeed_scraper_selenium.py
│   ├── linkedin_scraper_selenium.py
│   ├── glassdoor_scraper_selenium.py
│   ├── ziprecruiter_scraper_selenium.py
│   └── dice_scraper_selenium.py (disabled)
├── templates/
│   └── dashboard.html         # Dashboard UI
└── test_fixed_scrapers.py     # Test script
```

---

## ⚙️ Configuration

### Job Searches

Edit `config.py` → `JOB_SEARCH_QUERIES`:

```python
JOB_SEARCH_QUERIES = [
    {"keywords": "AI Engineer", "location": "Remote"},
    {"keywords": "Machine Learning Engineer", "location": "Bengaluru"},
    {"keywords": "LLM Engineer", "location": "Hyderabad"},
    # ... add more searches
]
```

### Portals

Edit `config.py` → `ENABLED_PORTALS`:

```python
ENABLED_PORTALS = [
    "indeed",        # ✅ Working
    "linkedin",      # ✅ Working
    "ziprecruiter",  # ✅ Working
    "glassdoor",     # ✅ Working
]
```

### LinkedIn (Optional)

For better LinkedIn results, add credentials to `.env`:

```bash
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password
```

Or edit `config.py` directly.

### Notifications (Optional)

Edit `config.py` for Discord/Slack/Telegram webhooks:

```python
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/..."
SLACK_WEBHOOK_URL = "https://hooks.slack.com/services/..."
TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "your_chat_id"
```

---

## 🛠️ Technical Details

### Selenium Anti-Detection Features

- Headless Chrome with stealth options
- `--disable-blink-features=AutomationControlled`
- Random user-agent rotation
- Human-like delays (2-5 seconds)
- Slow scrolling simulation
- WebDriver property hiding via CDP commands

### Scraping Strategy

1. **Navigate** to job portal search URL
2. **Wait** for page load (3-5 seconds)
3. **Scroll** slowly to load dynamic content
4. **Extract** HTML with BeautifulSoup
5. **Parse** job cards with flexible selectors
6. **Filter** promoted/sponsored jobs
7. **Deduplicate** using SQLite database
8. **Store** jobs with metadata

### Database Schema

```sql
CREATE TABLE jobs (
    job_id TEXT PRIMARY KEY,
    portal TEXT,
    title TEXT,
    company TEXT,
    location TEXT,
    description TEXT,
    url TEXT UNIQUE,
    posted_date TEXT,
    scraped_at TIMESTAMP,
    salary TEXT,
    job_type TEXT,
    is_promoted BOOLEAN,
    is_sponsored BOOLEAN,
    is_reposted BOOLEAN,
    keywords TEXT,
    raw_data TEXT
);
```

---

## 🔧 Troubleshooting

### "No module named 'webdriver_manager'"

```bash
pip install webdriver-manager selenium
```

### Chrome Driver Issues

The system automatically downloads ChromeDriver. If issues persist:

```bash
pip install --upgrade webdriver-manager
```

### LinkedIn Not Working

LinkedIn blocks automated logins. The scraper works WITHOUT login by scraping public job listings. This is expected and normal.

### Glassdoor Shows 0 Jobs

Glassdoor frequently changes HTML structure. The scraper has 5-tier fallback selectors. If it fails, it may be blocking your IP. Try:
1. Restart the system (new browser session)
2. Temporarily disable Glassdoor in `config.py`

### ZipRecruiter Missing Data

If company/location is empty, the scraper falls back to search query values. This is normal for some job cards.

---

## 📊 Expected Results

### Per Portal (Single Test)
- **Indeed**: 13-20 jobs
- **LinkedIn**: 40-60 jobs (global)
- **ZipRecruiter**: 15-25 jobs
- **Glassdoor**: 10-25 jobs

### Per 30-Min Cycle (70 searches)
- **Total scraped**: 500-1000 jobs
- **Unique jobs**: 200-400 jobs
- **Relevant jobs**: 100-200 jobs (for your profile)

### Daily (48 cycles)
- **~30,000 jobs scraped**
- **~5,000 unique jobs**
- **~1,000-2,000 highly relevant**

---

## 🎯 Job Locations Covered

**Remote** (Priority)

**Tier 1 — Major Tech Hubs**:
- Bengaluru, Karnataka
- Hyderabad, Telangana
- Mumbai, Maharashtra
- Delhi / NCR (Noida, Gurgaon)
- Pune, Maharashtra

**Tier 2 — Growing Tech Cities**:
- Chennai, Tamil Nadu
- Ahmedabad, Gujarat
- Kolkata, West Bengal
- Kochi, Kerala
- Chandigarh
- Jaipur, Rajasthan
- Coimbatore, Tamil Nadu
- Nagpur, Maharashtra
- Indore, Madhya Pradesh
- Bhubaneswar, Odisha

**Tier 3 — Emerging Hubs**:
- Mysuru, Karnataka
- Thiruvananthapuram, Kerala
- Visakhapatnam, Andhra Pradesh
- Mangaluru, Karnataka
- Nashik, Maharashtra

---

## 🚦 System Status

| Component | Status | Notes |
|-----------|--------|-------|
| Indeed | ✅ Working | 150-300 jobs/cycle |
| LinkedIn | ✅ Working | 200-400 jobs/cycle |
| ZipRecruiter | ✅ Working | 100-200 jobs/cycle |
| Glassdoor | ✅ Working | 50-100 jobs/cycle |
| Dice | ⏸️ Disabled | Timeout issues |
| Dashboard | ✅ Working | Port 5000 |
| Database | ✅ Working | SQLite |
| Notifications | ✅ Optional | Discord/Slack/Telegram |

**Overall**: 4/5 portals working (80% success rate)

---

## 📝 License

MIT License - Free to use and modify

---

## 🤝 Support

For issues or questions:
1. Check `test_fixed_scrapers.py` results
2. Review terminal output for errors
3. Check `jobs.db` for stored jobs
4. Verify Chrome/ChromeDriver installation

---

## 🎉 Success!

Once running:
1. Dashboard updates in real-time
2. New jobs appear every 30 minutes
3. Click job cards to apply
4. Filter by portal, time, location
5. No more manual job searching!

**Happy job hunting! 🚀**
