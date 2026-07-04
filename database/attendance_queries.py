from database.db import get_connection


# =========================
# MARK ATTENDANCE
# =========================
def mark_attendance(student_id, subject_code):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # prevent duplicate attendance per day
    cursor.execute("""
        SELECT id
        FROM attendance
        WHERE student_id=%s
        AND subject_code=%s
        AND attendance_date=CURDATE()
    """, (student_id, subject_code))

    existing = cursor.fetchone()

    if existing:
        conn.close()
        return False

    cursor.execute("""
        INSERT INTO attendance
        (
            student_id,
            subject_code,
            attendance_date,
            attendance_time,
            status
        )
        VALUES
        (
            %s,
            %s,
            CURDATE(),
            CURTIME(),
            'Present'
        )
    """, (student_id, subject_code))

    conn.commit()
    conn.close()

    return True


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
# CLASSES ATTENDED BY STUDENT
# =========================
def get_student_classes(student_id, subject_code):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE student_id=%s
        AND subject_code=%s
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