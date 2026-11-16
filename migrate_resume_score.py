import sqlite3

conn = sqlite3.connect(r'E:\Avinash\ai_job_tracker_setup\jobs.db', timeout=30.0)
cursor = conn.cursor()
try:
    cursor.execute('ALTER TABLE jobs ADD COLUMN resume_match_score INTEGER DEFAULT 0')
    conn.commit()
    print('Column added successfully')
except Exception as e:
    print(f'Column may already exist: {e}')
conn.close()
