import re

with open(r'E:\Avinash\ai_job_tracker_setup\config.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
    '# REMOTE — HIGHEST PRIORITY',
    '# PREFERENCE 1: Data Scientist anywhere across India'
)
text = text.replace(
    '{"keywords": "Junior Data Scientist", "location": "Remote"}',
    '{"keywords": "Data Scientist", "location": "India"}\n    {"keywords": "Junior Data Scientist", "location": "India"}'
)

with open(r'E:\Avinash\ai_job_tracker_setup\config.py', 'w', encoding='utf-8') as f:
    f.write(text)
