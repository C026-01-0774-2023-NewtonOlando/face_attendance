from datetime import datetime
from database.db import get_connection


def mark_attendance(student_id, subject_code):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)

        now = datetime.now()
        today = now.date()
        now_time = now.time().replace(microsecond=0)

        # Check if a record already exists (e.g. pre-marked Absent)
        cursor.execute(
            """
            SELECT id
            FROM attendance
            WHERE student_id = %s
              AND subject_code = %s
              AND attendance_date = %s
            """,
            (student_id, subject_code, today)
        )

        existing = cursor.fetchone()

        if existing:
            cursor.execute(
                """
                UPDATE attendance
                SET attendance_time = %s, status = 'Present'
                WHERE id = %s
                """,
                (now_time, existing["id"])
            )
        else:
            cursor.execute(
                """
                INSERT INTO attendance
                (student_id, subject_code, attendance_date, attendance_time, status)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (student_id, subject_code, today, now_time, "Present")
            )

        conn.commit()
        return True

    finally:
        conn.close()


def mark_absent_students(subject_code, attendance_date):
    from database.student_queries import get_all_students

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)

        students = get_all_students()

        for student in students:
            student_id = student["student_id"]

            cursor.execute(
                """
                SELECT id
                FROM attendance
                WHERE student_id = %s
                  AND subject_code = %s
                  AND attendance_date = %s
                """,
                (student_id, subject_code, attendance_date)
            )

            if cursor.fetchone():
                continue

            cursor.execute(
                """
                INSERT INTO attendance
                (student_id, subject_code, attendance_date, attendance_time, status)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (student_id, subject_code, attendance_date, "00:00:00", "Absent")
            )

        conn.commit()
        return True

    finally:
        conn.close()


def close_class(subject_code):
    today = datetime.now().date()
    return mark_absent_students(subject_code, today)


# =========================
# GET ALL ATTENDANCE (REQUIRED BY app.py)
# =========================
def get_all_attendance():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM attendance
        ORDER BY attendance_date DESC, attendance_time DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows


# =========================
# GET STUDENT ATTENDANCE
# =========================
def get_student_attendance(student_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM attendance
        WHERE student_id=%s
        ORDER BY attendance_date DESC, attendance_time DESC
    """, (student_id,))

    rows = cursor.fetchall()
    conn.close()

    return rows


# =========================
# GET SUBJECT ATTENDANCE
# =========================
def get_subject_attendance(subject_code):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM attendance
        WHERE subject_code=%s
        ORDER BY attendance_date DESC, attendance_time DESC
    """, (subject_code,))

    rows = cursor.fetchall()
    conn.close()

    return rows


# =========================
# TOTAL CLASSES (BY SUBJECT)
# =========================
def get_total_classes(subject_code):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(DISTINCT attendance_date)
        FROM attendance
        WHERE subject_code=%s
    """, (subject_code,))

    total = cursor.fetchone()[0]
    conn.close()

    return total


# =========================
# CLASSES ATTENDED BY STUDENT (Present only)
# =========================
def get_student_classes(student_id, subject_code):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE student_id=%s
        AND subject_code=%s
        AND status='Present'
    """, (student_id, subject_code))

    total = cursor.fetchone()[0]
    conn.close()

    return total


# =========================
# ATTENDANCE PERCENTAGE
# =========================
def get_attendance_percentage(student_id, subject_code):

    attended = get_student_classes(student_id, subject_code)
    total = get_total_classes(subject_code)

    if total == 0:
        return 0.0

    return round((attended / total) * 100, 2)
