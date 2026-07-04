import sqlite3
import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "school.db"
)

conn = sqlite3.connect(DB_PATH)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    student_id TEXT,

    subject_code TEXT,

    attendance_date TEXT,

    attendance_time TEXT,

    status TEXT

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    subject_code TEXT UNIQUE,

    subject_name TEXT

)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS timetable (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    subject_code TEXT,

    day_name TEXT,

    start_time TEXT,

    end_time TEXT

)
""")

conn.commit()
conn.close()

print("Database created successfully.")