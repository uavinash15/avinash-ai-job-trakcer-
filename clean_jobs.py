import sqlite3

conn = sqlite3.connect('D:\\ai job tracker\\jobs.db')
cursor = conn.cursor()

keywords = ["senior", "sr.", " sr ", "lead", "principal", "manager", "director", "head", "vp", "president", "staff", "architect", "experienced"]

query_parts = []
for kw in keywords:
    query_parts.append(f"LOWER(title) LIKE '%{kw}%'")

query = f"DELETE FROM jobs WHERE {' OR '.join(query_parts)}"
cursor.execute(query)
conn.commit()

print(f"Deleted {cursor.rowcount} senior jobs.")
conn.close()
