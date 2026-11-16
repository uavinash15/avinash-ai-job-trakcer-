"""
Cumulative Skill Tracker and Market Intelligence Analyzer (AI / Data Science Edition)
Accumulates all skills across past and future scraping cycles for AI / Data Science roles.
Never wipes previous cycles' data — every new job discovered is permanently
saved to the cumulative archive table, and the Excel summary reflects the full running total.
NOTE: QA / SDET / Testing roles are excluded here and tracked separately in qa_skill_tracker.py.
Includes Last Updated timestamp (date & time) prominently on every sheet.
"""

import sqlite3
import re
import os
from collections import defaultdict
from datetime import datetime
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import role_classifier as rc

DB_PATH = r"E:\Avinash\ai_job_tracker_setup\jobs.db"
OUTPUT_EXCEL = r"E:\Avinash\ai_job_tracker_setup\skill_tracker.xlsx"

# Curated catalog of tech & industry skills across AI / Data Science / Engineering
SKILL_CATALOG = {
    # Core Programming Languages
    "Python": [r"\bpython\b"],
    "SQL": [r"\bsql\b"],
    "R": [r"\br\b(?:\s+(?:programming|language|developer|data))?"],
    "Java": [r"\bjava\b"],
    "C++": [r"\bc\+\+\b"],
    "Scala": [r"\bscala\b"],
    "JavaScript / TypeScript": [r"\bjavascript\b", r"\btypescript\b"],
    
    # Machine Learning & Deep Learning
    "Machine Learning": [r"\bmachine learning\b", r"\bml\b"],
    "Deep Learning": [r"\bdeep learning\b"],
    "Computer Vision": [r"\bcomputer vision\b", r"\bopencv\b"],
    "NLP / Text Processing": [r"\bnlp\b", r"\bnatural language processing\b", r"\btext processing\b"],
    "TensorFlow": [r"\btensorflow\b"],
    "PyTorch": [r"\bpytorch\b"],
    "Keras": [r"\bkeras\b"],
    "Scikit-Learn": [r"\bscikit-learn\b", r"\bsklearn\b"],
    "XGBoost / LightGBM": [r"\bxgboost\b", r"\blightgbm\b", r"\bgradient boosting\b"],
    "Neural Networks (LSTM / GRU / CNN)": [r"\bneural networks?\b", r"\blstm\b", r"\bgru\b", r"\bcnn\b"],
    
    # Generative AI & LLMs
    "Generative AI": [r"\bgenerative ai\b", r"\bgenai\b", r"\bgen ai\b"],
    "LLMs (Large Language Models)": [r"\bllm\b", r"\bllms\b", r"\blarge language models?\b"],
    "RAG (Retrieval-Augmented Gen)": [r"\brag\b", r"\bretrieval[- ]augmented\b"],
    "Prompt Engineering": [r"\bprompt engineering\b"],
    "LangChain / LlamaIndex": [r"\blangchain\b", r"\bllamaindex\b"],
    "Transformers / Hugging Face": [r"\bhugging face\b", r"\bhuggingface\b", r"\btransformers?\b", r"\bbert\b"],
    "Vector DBs (FAISS / Pinecone / Chroma)": [r"\bfaiss\b", r"\bpinecone\b", r"\bchromadb\b", r"\bvector (?:database|db|index)\b"],
    
    # Data Engineering & Big Data
    "Data Analysis / Analytics": [r"\bdata analysis\b", r"\bdata analytics\b"],
    "Pandas / NumPy": [r"\bpandas\b", r"\bnumpy\b"],
    "Spark / PySpark": [r"\bspark\b", r"\bpyspark\b"],
    "Kafka": [r"\bkafka\b"],
    "Airflow": [r"\bairflow\b"],
    "Hadoop": [r"\bhadoop\b"],
    "ETL / Data Pipelines": [r"\betl\b", r"\bdata pipelines?\b"],
    "Data Warehousing (Snowflake / BigQuery / Redshift)": [r"\bsnowflake\b", r"\bbigquery\b", r"\bredshift\b"],
    
    # Cloud & DevOps
    "AWS": [r"\baws\b", r"\bamazon web services\b"],
    "Azure": [r"\bazure\b"],
    "GCP (Google Cloud)": [r"\bgcp\b", r"\bgoogle cloud\b"],
    "Docker / Containers": [r"\bdocker\b", r"\bcontainers?\b"],
    "Kubernetes": [r"\bkubernetes\b", r"\bk8s\b"],
    "MLOps / CI/CD": [r"\bmlops\b", r"\bci/cd\b", r"\bcicd\b", r"\bmodel deployment\b"],
    "Git / Version Control": [r"\bgit\b", r"\bgithub\b", r"\bgitlab\b"],
    
    # Web Frameworks & APIs
    "FastAPI": [r"\bfastapi\b"],
    "Flask": [r"\bflask\b"],
    "Django": [r"\bdjango\b"],
    "Streamlit": [r"\bstreamlit\b"],
    "REST APIs / Microservices": [r"\brest api\b", r"\brestful\b", r"\bmicroservices\b"],
    
    # BI & Visualization
    "Power BI": [r"\bpower bi\b", r"\bpowerbi\b"],
    "Tableau": [r"\btableau\b"],
    "Excel / Advanced Excel": [r"\bexcel\b", r"\badvanced excel\b"],
    "Matplotlib / Seaborn": [r"\bmatplotlib\b", r"\bseaborn\b"],
    
    # Statistics & Modeling
    "Statistical Analysis & Modeling": [r"\bstatistical analysis\b", r"\bstatistics\b", r"\bregression\b", r"\bclustering\b", r"\btime[- ]series\b"],
    "A/B Testing & Hypothesis Testing": [r"\ba/b testing\b", r"\bhypothesis testing\b"]
}

def is_qa_job(title: str) -> bool:
    """Identify if a job is a QA / SDET / Testing role so we keep it out of AI tracker."""
    t = (title or '').lower()
    qa_patterns = [
        r'\bqa\b', r'\bquality assurance\b', r'\bsdet\b', r'\btest engineer\b',
        r'\bautomation test\b', r'\bsoftware test\b', r'\btest automation\b',
        r'\btesting\b', r'\btester\b', r'\bapi test\b', r'\bqc\b', r'\bquality engineer\b'
    ]
    return any(re.search(p, t) for p in qa_patterns)

def init_archive_table(conn):
    """Ensure the cumulative table exists in SQLite and clean any QA jobs."""
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cumulative_skills_archive (
            job_id TEXT PRIMARY KEY,
            title TEXT,
            company TEXT,
            portal TEXT,
            url TEXT,
            description TEXT,
            detected_skills TEXT,
            skill_count INTEGER,
            first_seen_at TEXT
        )
    """)
    cursor.execute("""
        DELETE FROM cumulative_skills_archive
        WHERE LOWER(title) LIKE '%qa%'
           OR LOWER(title) LIKE '%quality assurance%'
           OR LOWER(title) LIKE '%sdet%'
           OR LOWER(title) LIKE '%test%'
           OR LOWER(title) LIKE '%testing%'
           OR LOWER(title) LIKE '%part time%'
           OR LOWER(title) LIKE '%part-time%'
           OR LOWER(title) LIKE '%content writer%'
           OR LOWER(title) LIKE '%data entry%'
           OR LOWER(title) LIKE '%digital marketing%'
           OR LOWER(title) LIKE '%customer support%'
           OR LOWER(title) LIKE '%hr recruiter%'
    """)
    conn.commit()

def extract_skills_from_text(title: str, description: str):
    """Scan title + description and return matched skill names."""
    full_text = f"{(title or '').lower()} {(description or '').lower()}"
    detected = []
    for skill_name, patterns in SKILL_CATALOG.items():
        for pat in patterns:
            if re.search(pat, full_text):
                detected.append(skill_name)
                break
    return detected

def sync_new_jobs_to_archive(conn):
    """
    Find all AI/Data Science jobs in the active 'jobs' table that are not yet in
    'cumulative_skills_archive', extract their skills, and permanently store them.
    Filters out QA roles (which are handled by qa_skill_tracker.py).
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT j.job_id, j.title, j.company, j.portal, j.url, j.description, j.scraped_at
        FROM jobs j
        LEFT JOIN cumulative_skills_archive a ON j.job_id = a.job_id
        WHERE a.job_id IS NULL
    """)
    new_jobs = cursor.fetchall()
    
    if new_jobs:
        insert_records = []
        for row in new_jobs:
            job_id, title, company, portal, url, description, scraped_at = row
            
            # Skip QA jobs - they belong in qa_skill_tracker.xlsx
            if is_qa_job(title):
                continue

            # CRITICAL: Do NOT add part-time jobs or non-technical / non-AI-DS roles into skills tracker
            if rc.is_excluded_from_skill_tracker(title, description):
                continue
                
            skills = extract_skills_from_text(title, description)
            skills_str = ", ".join(skills) if skills else "None detected"
            seen_time = scraped_at or datetime.now().isoformat()
            
            insert_records.append((
                job_id,
                title or "Unknown Title",
                (company or "Unknown Company").strip(),
                portal or "Portal",
                url or "",
                description or "",
                skills_str,
                len(skills),
                seen_time
            ))
            
        if insert_records:
            print(f"[AI Skill Tracker] Ingesting {len(insert_records)} new AI/DS jobs into cumulative archive...")
            cursor.executemany("""
                INSERT OR IGNORE INTO cumulative_skills_archive 
                (job_id, title, company, portal, url, description, detected_skills, skill_count, first_seen_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, insert_records)
            conn.commit()
            print(f"[AI Skill Tracker] Added {len(insert_records)} jobs to AI cumulative archive.")

def analyze_skills():
    """
    Reads from the permanent cumulative archive, builds the cumulative Excel summary,
    and updates the single Excel sheet without ever wiping past cycle data.
    Mentions the exact Last Updated date & time at the top of each sheet.
    """
    print(f"Connecting to {DB_PATH} for AI/Data Science skill analysis...")
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    init_archive_table(conn)
    
    # 1. Sync any new scraped jobs from the current cycle into cumulative archive
    sync_new_jobs_to_archive(conn)
    
    # 2. Query ALL cumulative historical records from the archive
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cumulative_skills_archive ORDER BY first_seen_at DESC")
    all_records = cursor.fetchall()
    conn.close()
    
    total_cumulative_jobs = len(all_records)
    print(f"[AI Skill Tracker] Total historical jobs in AI tracker: {total_cumulative_jobs}")
    
    if total_cumulative_jobs == 0:
        print("[AI Skill Tracker] No jobs recorded yet.")
        return []
        
    skill_job_counts = defaultdict(int)
    skill_companies = defaultdict(set)
    job_level_records = []
    
    for row in all_records:
        title = row['title'] or "Unknown Title"
        company = (row['company'] or "Unknown Company").strip()
        skills_str = row['detected_skills'] or ""
        
        skills_list = [s.strip() for s in skills_str.split(",") if s.strip() and s.strip() != "None detected"]
        for skill in skills_list:
            if skill in SKILL_CATALOG:
                skill_job_counts[skill] += 1
                if company and company.lower() != "unknown company":
                    skill_companies[skill].add(company)
                    
        job_level_records.append({
            "Job ID": row['job_id'],
            "First Seen Date": (row['first_seen_at'] or "")[:10],
            "Job Title": title,
            "Company": company,
            "Portal": row['portal'],
            "Detected Skills": skills_str,
            "Skill Count": row['skill_count'],
            "Job URL": row['url']
        })
        
    # Build Cumulative Summary Sheet
    summary_data = []
    for skill_name in SKILL_CATALOG.keys():
        count = skill_job_counts[skill_name]
        pct = round((count / total_cumulative_jobs) * 100, 1) if total_cumulative_jobs > 0 else 0
        comp_list = sorted(list(skill_companies[skill_name]))
        num_companies = len(comp_list)
        companies_str = ", ".join(comp_list) if comp_list else "None listed"
        
        summary_data.append({
            "Skill / Technology": skill_name,
            "Cumulative Mentions (Total)": count,
            "% of All Scraped Jobs": f"{pct}%",
            "Unique Companies Demanding": num_companies,
            "All Companies (Cumulative)": companies_str
        })
        
    df_summary = pd.DataFrame(summary_data)
    df_summary.sort_values(by="Cumulative Mentions (Total)", ascending=False, inplace=True)
    
    df_jobs = pd.DataFrame(job_level_records)
    
    update_dt = datetime.now()
    update_str = update_dt.strftime("%A, %d-%b-%Y at %I:%M:%S %p")
    
    print(f"Exporting AI/DS intelligence to {OUTPUT_EXCEL} (Last Updated: {update_str})...")
    try:
        with pd.ExcelWriter(OUTPUT_EXCEL, engine='openpyxl') as writer:
            df_summary.to_excel(writer, sheet_name="Skill Demand Summary", index=False)
            df_jobs.to_excel(writer, sheet_name="All Scraped Jobs Breakdown", index=False)
            
        # Apply clean styling & top timestamp banner
        wb = openpyxl.load_workbook(OUTPUT_EXCEL)
        header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        thin_border = Border(
            left=Side(style='thin', color='D9D9D9'),
            right=Side(style='thin', color='D9D9D9'),
            top=Side(style='thin', color='D9D9D9'),
            bottom=Side(style='thin', color='D9D9D9')
        )
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            ws.views.sheetView[0].showGridLines = True
            
            # Insert 2 rows at top for the Last Updated Banner and spacer
            ws.insert_rows(1, 2)
            
            last_col_letter = get_column_letter(ws.max_column)
            ws.merge_cells(f"A1:{last_col_letter}1")
            banner_cell = ws["A1"]
            banner_cell.value = f"LAST UPDATED: {update_str}  |  TOTAL CUMULATIVE AI/DS JOBS: {total_cumulative_jobs:,}"
            banner_cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            banner_cell.fill = PatternFill(start_color="0D233A", end_color="0D233A", fill_type="solid")
            banner_cell.alignment = Alignment(horizontal="center", vertical="center")
            ws.row_dimensions[1].height = 26
            ws.row_dimensions[2].height = 8
            
            # Row 3 is now the Table Header row
            for cell in ws[3]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                
            # Row 4 onwards are data rows
            for row in ws.iter_rows(min_row=4):
                for cell in row:
                    cell.border = thin_border
                    cell.alignment = Alignment(vertical="top")
                    
            ws.row_dimensions[3].height = 28
            
            for col in ws.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    if cell.row in (1, 2):
                        continue
                    val_str = str(cell.value or "")
                    if len(val_str) > max_len:
                        max_len = min(len(val_str), 60)
                ws.column_dimensions[col_letter].width = max(max_len + 3, 12)
                
            if sheet_name == "Skill Demand Summary":
                ws.column_dimensions['A'].width = 30
                ws.column_dimensions['B'].width = 24
                ws.column_dimensions['C'].width = 22
                ws.column_dimensions['D'].width = 26
                ws.column_dimensions['E'].width = 85
            elif sheet_name == "All Scraped Jobs Breakdown":
                ws.column_dimensions['A'].width = 16
                ws.column_dimensions['B'].width = 16
                ws.column_dimensions['C'].width = 35
                ws.column_dimensions['D'].width = 25
                ws.column_dimensions['E'].width = 15
                ws.column_dimensions['F'].width = 50
                ws.column_dimensions['G'].width = 14
                ws.column_dimensions['H'].width = 35

        wb.save(OUTPUT_EXCEL)
        print(f"SUCCESS! AI Cumulative Excel sheet updated successfully with timestamp [{update_str}].")
    except PermissionError:
        print(f"[Notice] Could not overwrite {OUTPUT_EXCEL} because the file is currently open in Excel. Close Excel to apply new updates.")
    except Exception as e:
        print(f"Error saving Excel file: {e}")

    top_skills = df_summary.head(15)[["Skill / Technology", "Cumulative Mentions (Total)", "Unique Companies Demanding"]].to_dict(orient="records")
    return top_skills

if __name__ == "__main__":
    analyze_skills()
