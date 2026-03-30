import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# 🔷 USERS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    skills TEXT,
    experience TEXT
)
""")

# 🔷 JOBS TABLE (UPDATED ✅)
cursor.execute("""
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_title TEXT,
    skills_required TEXT,
    description TEXT,
    company TEXT,
    location TEXT,
    salary TEXT
)
""")

# 🔷 RECOMMENDATIONS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS recommendations (
    user_id INTEGER,
    job_id INTEGER,
    score REAL
)
""")

conn.commit()
conn.close()

print("Database created successfully!")