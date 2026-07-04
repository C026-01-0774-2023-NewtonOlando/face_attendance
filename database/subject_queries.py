from database.db import get_connection
from datetime import datetime


# =========================
# GET ALL SUBJECTS
# =========================
def get_all_subjects():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM subjects
        ORDER BY day_of_week, start_time
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows


# =========================
# ADD SUBJECT
# =========================
def add_subject(subject_code, subject_name, day_of_week, start_time, end_time):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO subjects
        (
            subject_code,
            subject_name,
            day_of_week,
            start_time,
            end_time
        )
        VALUES (%s,%s,%s,%s,%s)
    """, (subject_code, subject_name, day_of_week, start_time, end_time))

    conn.commit()
    conn.close()


# =========================
# DELETE SUBJECT
# =========================
def delete_subject(subject_code):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM subjects
        WHERE subject_code=%s
    """, (subject_code,))

    conn.commit()
    conn.close()


# =========================
# GET CURRENT SUBJECT (IMPORTANT)
# =========================
def get_current_subject():

    now = datetime.now()

    current_day = now.strftime("%A")
    current_time = now.strftime("%H:%M:%S")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM subjects
        WHERE day_of_week=%s
        AND start_time <= %s
        AND end_time >= %s
        LIMIT 1
    """, (
        current_day,
        current_time,
        current_time
    ))

    subject = cursor.fetchone()
    conn.close()

    return subject