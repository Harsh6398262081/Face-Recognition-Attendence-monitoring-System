import sqlite3

conn = sqlite3.connect("database.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
name TEXT,
student_id TEXT,
department TEXT
)
""")

conn.commit()