"""
AI Resume Tailor.
Takes a specific job description and uses Google Gemini to tailor the 
base LaTeX resume to match the keywords and aim for an 85+ ATS score.
"""
import os
import sqlite3
from dotenv import load_dotenv

# Please install using: pip install google-genai
try:
    from google import genai
except ImportError:
    print("Missing library! Please run: pip install google-genai")
    exit(1)

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

BASE_RESUME_PATH = r"E:\Avinash\ai_job_tracker_setup\base_resume.tex"
OUTPUT_DIR = r"E:\Avinash\ai_job_tracker_setup\tailored_resumes"

def get_base_resume():
    if not os.path.exists(BASE_RESUME_PATH):
        print(f"Error: Could not find base resume at {BASE_RESUME_PATH}")
        return ""
    with open(BASE_RESUME_PATH, 'r', encoding='utf-8') as f:
        return f.read()

def tailor_resume_for_job(job_id: str, job_title: str, company: str, job_description: str):
    if not GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY not found in your .env file.")
        print("Please add it like this: GEMINI_API_KEY=your_key_here")
        return None
        
    client = genai.Client(api_key=GEMINI_API_KEY)
    base_tex = get_base_resume()
    if not base_tex:
        return None
    
    prompt = f"""
    You are an expert ATS resume writer and LaTeX engineer. 
    I am applying for the {job_title} role at {company}.
    
    Here is the Job Description:
    {job_description}
    
    Here is my Base Resume in LaTeX format:
    {base_tex}
    
    INSTRUCTIONS:
    1. Tailor the 'Professional Summary' and 'Projects' bullet points to match the keywords in the Job Description.
    2. Ensure the technical skills section highlights tools they specifically asked for.
    3. Aim for an ATS score >= 85.
    4. CRITICAL: DO NOT invent, exaggerate, or fabricate any experience. Only reword, reorder, and re-emphasize my REAL experience to match their exact wording (e.g., if they say "LLM", ensure "LLM" is heavily featured if I already have it).
    5. Output ONLY the raw, compile-ready LaTeX code. Do not include markdown blocks like ```latex. Do not add any conversational text.
    """
    
    print(f"Generating tailored LaTeX resume for {company} using Gemini...")
    
    try:
        models_to_try = [
            'gemini-3-flash-preview',
            'gemini-3.1-flash-lite-preview',
            'gemini-3.5-flash-lite',
            'gemini-flash-latest'
        ]
        response = None
        last_err = None
        import time
        
        for model_name in models_to_try:
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                    )
                    if response and response.text:
                        break
                except Exception as e:
                    last_err = e
                    err_str = str(e)
                    if "503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str:
                        print(f"[{model_name}] Busy (Attempt {attempt+1}/2). Retrying...")
                        time.sleep(2)
                    else:
                        break
            if response and response.text:
                break
                
        if not response or not response.text:
            raise last_err
        
        latex_content = response.text.strip()
        # Clean up markdown if the LLM accidentally included it
        if latex_content.startswith('```latex'):
            latex_content = latex_content[8:]
        if latex_content.startswith('```'):
            latex_content = latex_content[3:]
        if latex_content.endswith('```'):
            latex_content = latex_content[:-3]
            
        safe_company = "".join(x for x in company if x.isalnum() or x.isspace()).replace(" ", "_")
        company_dir = os.path.join(OUTPUT_DIR, safe_company)
        os.makedirs(company_dir, exist_ok=True)
        
        out_path = os.path.join(company_dir, f"Avinash_Resume_{safe_company}.tex")
        
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(latex_content.strip())
            
        print(f"Success! Tailored LaTeX saved to:\n   {out_path}")
        
        # 1. Automatically convert LaTeX to PDF
        print("Attempting to automatically compile PDF using pdflatex...")
        # Note: This requires pdflatex to be installed on your Windows machine (e.g., MiKTeX)
        compile_cmd = f'pdflatex -output-directory="{company_dir}" "{out_path}"'
        result = os.system(compile_cmd)
        
        if result == 0:
            print("[SUCCESS] PDF generated successfully in the same folder!")
        else:
            print("[WARNING] PDF generation failed. (Do you have MiKTeX / pdflatex installed?)")
            
        # 2. Automatically mark as 'Reviewed' in the database
        try:
            conn = sqlite3.connect(r"E:\Avinash\ai_job_tracker_setup\jobs.db", timeout=30.0)
            cursor = conn.cursor()
            cursor.execute("UPDATE jobs SET is_reviewed = 1 WHERE job_id = ?", (job_id,))
            conn.commit()
            conn.close()
            print("[SUCCESS] Job automatically marked as 'Reviewed' in your dashboard.")
        except Exception as db_err:
            print(f"[ERROR] Could not mark as reviewed: {db_err}")

        return out_path
        
    except Exception as e:
        print(f"Failed to generate resume: {e}")
        return None

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Tailor resume for a specific Job ID in the database")
    parser.add_argument("job_id", help="The Job ID from jobs.db to tailor the resume for")
    args = parser.parse_args()
    
    # Fetch job from DB
    conn = sqlite3.connect(r"E:\Avinash\ai_job_tracker_setup\jobs.db", timeout=30.0)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (args.job_id,))
    job = cursor.fetchone()
    conn.close()
    
    if job:
        tailor_resume_for_job(job['job_id'], job['title'], job['company'], job['description'])
        
        # Parallelly generate and print tailored referral messages for outreach
        try:
            from referral_generator import print_referral_kit_console
            print_referral_kit_console(dict(job))
        except Exception as ref_err:
            print(f"[NOTE] Could not print referral kit: {ref_err}")
    else:
        print(f"Job ID {args.job_id} not found in the database.")
