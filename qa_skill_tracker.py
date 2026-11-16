"""
Cumulative QA & Automation Skill Tracker (Dedicated QA Edition)
Tracks and accumulates skills, tools, and company demand specifically for:
QA Automation Engineer, SDET, Software Test Engineer, API Test Engineer,
and Quality Assurance roles.
Saves cumulative market intelligence to qa_skill_tracker.xlsx.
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
OUTPUT_EXCEL = r"E:\Avinash\ai_job_tracker_setup\qa_skill_tracker.xlsx"

# Curated catalog of QA & SDET industry skills for 0-4 YOE roles
QA_SKILL_CATALOG = {
    # 1. Automation Tools & Frameworks
    "Selenium": [r"\bselenium\b"],
    "PyTest": [r"\bpytest\b"],
    "Playwright": [r"\bplaywright\b"],
    "Cypress": [r"\bcypress\b"],
    "Robot Framework": [r"\brobot framework\b"],
    "TestNG": [r"\btestng\b"],
    "Appium (Mobile Automation)": [r"\bappium\b", r"\bmobile testing\b"],
    "Cucumber / BDD (Gherkin)": [r"\bcucumber\b", r"\bbdd\b", r"\bgherkin\b"],
    "JUnit": [r"\bjunit\b"],
    "Automation Framework Design": [r"\bframework design\b", r"\bdata[- ]driven framework\b", r"\bhybrid framework\b", r"\bpage object model\b", r"\bpom\b"],
    
    # 2. API Testing & Web Services
    "Postman": [r"\bpostman\b"],
    "REST API / Web Services Testing": [r"\brest api\b", r"\brestful\b", r"\bapi testing\b", r"\bweb services?\b"],
    "Rest Assured": [r"\brest[- ]?assured\b"],
    "SoapUI": [r"\bsoapui\b", r"\bsoap\b"],
    "Swagger / OpenAPI": [r"\bswagger\b", r"\bopenapi\b"],
    "Newman": [r"\bnewman\b"],
    
    # 3. Core Programming & Scripting
    "Python": [r"\bpython\b"],
    "Java": [r"\bjava\b"],
    "JavaScript / TypeScript": [r"\bjavascript\b", r"\btypescript\b"],
    "SQL / Database Verification": [r"\bsql\b", r"\bdatabase testing\b", r"\bqueries\b"],
    
    # 4. CI/CD & DevOps for QA
    "Git / Version Control": [r"\bgit\b", r"\bgithub\b", r"\bgitlab\b"],
    "Jenkins": [r"\bjenkins\b"],
    "CI/CD Pipelines": [r"\bci/cd\b", r"\bcicd\b", r"\bcontinuous integration\b"],
    "Docker / Containers": [r"\bdocker\b", r"\bcontainers?\b"],
    "Maven / Gradle": [r"\bmaven\b", r"\bgradle\b"],
    
    # 5. Performance & Security Testing
    "JMeter": [r"\bjmeter\b"],
    "LoadRunner": [r"\bloadrunner\b"],
    "Performance / Load Testing": [r"\bperformance testing\b", r"\bload testing\b", r"\bstress testing\b"],
    "Security / Vulnerability Testing": [r"\bsecurity testing\b", r"\bpenetration testing\b", r"\bowasp\b"],
    
    # 6. Test Management & Defect Tracking
    "Jira": [r"\bjira\b"],
    "TestRail": [r"\btestrail\b"],
    "Zephyr": [r"\bzephyr\b"],
    "Confluence": [r"\bconfluence\b"],
    "Agile / Scrum": [r"\bagile\b", r"\bscrum\b", r"\bsprint\b"],
    
    # 7. Testing Methodologies & Fundamentals
    "Manual Testing": [r"\bmanual testing\b"],
    "Automation Testing": [r"\bautomation testing\b", r"\btest automation\b"],
    "Functional Testing": [r"\bfunctional testing\b"],
    "Regression Testing": [r"\bregression testing\b"],
    "Smoke & Sanity Testing": [r"\bsmoke testing\b", r"\bsanity testing\b"],
    "System Integration Testing (SIT)": [r"\bsit\b", r"\bsystem integration\b"],
    "User Acceptance Testing (UAT)": [r"\buat\b", r"\buser acceptance\b"],
    "Test Cases / Test Plan Design": [r"\btest cases?\b", r"\btest plans?\b", r"\btest scenarios?\b"],
    
    # 8. Data & Backend QA
    "ETL Testing / Data Validation": [r"\betl testing\b", r"\bdata validation\b", r"\bdata integrity\b", r"\bdata quality\b"],
    "AI / ML Model Testing": [r"\bai testing\b", r"\bmodel evaluation\b", r"\bmodel testing\b", r"\bllm eval\b"]
}

def is_qa_job(title: str) -> bool:
    """Identify if a job is a QA / SDET / Testing role."""
    t = (title or '').lower()
    qa_patterns = [
        r'\bqa\b', r'\bquality assurance\b', r'\bsdet\b', r'\btest engineer\b',
        r'\bautomation test\b', r'\bsoftware test\b', r'\btest automation\b',
        r'\btesting\b', r'\btester\b', r'\bapi test\b', r'\bqc\b', r'\bquality engineer\b'
    ]
    return any(re.search(p, t) for p in qa_patterns)

def init_qa_archive_table(conn):
    """Ensure the cumulative QA table exists in SQLite and clean any part-time jobs."""
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cumulative_qa_skills_archive (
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
        DELETE FROM cumulative_qa_skills_archive
        WHERE LOWER(title) LIKE '%part time%'
           OR LOWER(title) LIKE '%part-time%'
    """)
    conn.commit()

def extract_qa_skills_from_text(title: str, description: str):
    """Scan title + description and return matched QA skills."""
    full_text = f"{(title or '').lower()} {(description or '').lower()}"
    detected = []
    for skill_name, patterns in QA_SKILL_CATALOG.items():
        for pat in patterns:
            if re.search(pat, full_text):
                detected.append(skill_name)
                break
    return detected

def sync_new_qa_jobs_to_archive(conn):
    """
    Find all QA roles in the active 'jobs' table that are not yet in
    'cumulative_qa_skills_archive', extract their QA skills, and permanently store them.
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT j.job_id, j.title, j.company, j.portal, j.url, j.description, j.scraped_at
        FROM jobs j
        LEFT JOIN cumulative_qa_skills_archive a ON j.job_id = a.job_id
        WHERE a.job_id IS NULL
    """)
    candidates = cursor.fetchall()
    
    if candidates:
        insert_records = []
        for row in candidates:
            job_id, title, company, portal, url, description, scraped_at = row
            
            # Only ingest genuine QA / SDET / Testing roles
            if not is_qa_job(title):
                continue

            # CRITICAL: Do NOT add part-time jobs into skills tracker
            if rc.is_part_time(title, description):
                continue
                
            skills = extract_qa_skills_from_text(title, description)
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
            print(f"[QA Skill Tracker] Ingesting {len(insert_records)} new QA/SDET jobs into cumulative archive...")
            cursor.executemany("""
                INSERT OR IGNORE INTO cumulative_qa_skills_archive 
                (job_id, title, company, portal, url, description, detected_skills, skill_count, first_seen_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, insert_records)
            conn.commit()
            print(f"[QA Skill Tracker] Added {len(insert_records)} QA jobs to cumulative archive.")

def analyze_qa_skills():
    """
    Reads from the permanent cumulative QA archive, builds the cumulative Excel summary,
    and updates qa_skill_tracker.xlsx without wiping past cycle data.
    Mentions the exact Last Updated date & time at the top of each sheet.
    """
    print(f"Connecting to {DB_PATH} for QA skill analysis...")
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    init_qa_archive_table(conn)
    
    # 1. Sync any new scraped QA jobs into the cumulative QA archive
    sync_new_qa_jobs_to_archive(conn)
    
    # 2. Query ALL historical QA records from the archive
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cumulative_qa_skills_archive ORDER BY first_seen_at DESC")
    all_records = cursor.fetchall()
    conn.close()
    
    total_cumulative_qa = len(all_records)
    print(f"[QA Skill Tracker] Total historical QA jobs in cumulative tracker: {total_cumulative_qa}")
    
    if total_cumulative_qa == 0:
        print("[QA Skill Tracker] No QA jobs recorded yet. They will accumulate as the scraper runs.")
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
            if skill in QA_SKILL_CATALOG:
                skill_job_counts[skill] += 1
                if company and company.lower() != "unknown company":
                    skill_companies[skill].add(company)
                    
        job_level_records.append({
            "Job ID": row['job_id'],
            "First Seen Date": (row['first_seen_at'] or "")[:10],
            "Job Title": title,
            "Company": company,
            "Portal": row['portal'],
            "Detected QA Skills": skills_str,
            "Skill Count": row['skill_count'],
            "Job URL": row['url']
        })
        
    # Build Cumulative QA Summary Sheet
    summary_data = []
    for skill_name in QA_SKILL_CATALOG.keys():
        count = skill_job_counts[skill_name]
        pct = round((count / total_cumulative_qa) * 100, 1) if total_cumulative_qa > 0 else 0
        comp_list = sorted(list(skill_companies[skill_name]))
        num_companies = len(comp_list)
        companies_str = ", ".join(comp_list) if comp_list else "None listed"
        
        summary_data.append({
            "QA Skill / Tool": skill_name,
            "Cumulative Mentions (Total)": count,
            "% of All QA Jobs": f"{pct}%",
            "Unique Companies Demanding": num_companies,
            "All Companies (Cumulative)": companies_str
        })
        
    df_summary = pd.DataFrame(summary_data)
    df_summary.sort_values(by="Cumulative Mentions (Total)", ascending=False, inplace=True)
    
    df_jobs = pd.DataFrame(job_level_records)
    
    update_dt = datetime.now()
    update_str = update_dt.strftime("%A, %d-%b-%Y at %I:%M:%S %p")
    
    print(f"Exporting QA intelligence to {OUTPUT_EXCEL} (Last Updated: {update_str})...")
    try:
        with pd.ExcelWriter(OUTPUT_EXCEL, engine='openpyxl') as writer:
            df_summary.to_excel(writer, sheet_name="QA Skill Demand Summary", index=False)
            df_jobs.to_excel(writer, sheet_name="All Scraped QA Jobs Breakdown", index=False)
            
        wb = openpyxl.load_workbook(OUTPUT_EXCEL)
        # Professional teal header theme for QA tracker
        header_fill = PatternFill(start_color="1A5276", end_color="1A5276", fill_type="solid")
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
            banner_cell.value = f"LAST UPDATED: {update_str}  |  TOTAL CUMULATIVE QA JOBS: {total_cumulative_qa:,}"
            banner_cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
            banner_cell.fill = PatternFill(start_color="0E3A5A", end_color="0E3A5A", fill_type="solid")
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
                
            if sheet_name == "QA Skill Demand Summary":
                ws.column_dimensions['A'].width = 32
                ws.column_dimensions['B'].width = 24
                ws.column_dimensions['C'].width = 20
                ws.column_dimensions['D'].width = 26
                ws.column_dimensions['E'].width = 85
            elif sheet_name == "All Scraped QA Jobs Breakdown":
                ws.column_dimensions['A'].width = 16
                ws.column_dimensions['B'].width = 16
                ws.column_dimensions['C'].width = 35
                ws.column_dimensions['D'].width = 25
                ws.column_dimensions['E'].width = 15
                ws.column_dimensions['F'].width = 50
                ws.column_dimensions['G'].width = 14
                ws.column_dimensions['H'].width = 35

        wb.save(OUTPUT_EXCEL)
        print(f"SUCCESS! QA Cumulative Excel sheet updated successfully with timestamp [{update_str}].")
    except PermissionError:
        print(f"[Notice] Could not overwrite {OUTPUT_EXCEL} because the file is currently open in Excel. Close Excel to apply new updates.")
    except Exception as e:
        print(f"Error saving QA Excel file: {e}")

    top_qa_skills = df_summary.head(15)[["QA Skill / Tool", "Cumulative Mentions (Total)", "Unique Companies Demanding"]].to_dict(orient="records")
    return top_qa_skills

if __name__ == "__main__":
    analyze_qa_skills()
