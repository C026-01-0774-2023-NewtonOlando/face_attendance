from datetime import datetime, timedelta
from database.db import get_connection
from database.subject_queries import get_all_subjects

# Minutes after class start_time before a student is marked "Late"
LATE_GRACE_MINUTES = 15


def _to_datetime_today(val, today):
    """Safely converts MySQL TIME (timedelta), str, or time to a datetime on today's date."""
    if isinstance(val, timedelta):
        total_secs = int(val.total_seconds())
        hours = (total_secs // 3600) % 24
        minutes = (total_secs % 3600) // 60
        seconds = total_secs % 60
        return datetime.combine(today, datetime.min.time()).replace(
            hour=hours, minute=minutes, second=seconds
        )
    if isinstance(val, str):
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                t = datetime.strptime(val.strip(), fmt).time()
                return datetime.combine(today, t)
            except ValueError:
                continue
    if hasattr(val, "hour"):
        return datetime.combine(today, val)
    return None


def _is_late(subject_code, today):
    subjects = get_all_subjects()
    for sub in subjects:
        if sub["subject_code"] == subject_code:
            start_time = sub.get("start_time")
            if start_time is None:
                return False
            class_start = _to_datetime_today(start_time, today)
            if class_start is None:
                return False
            late_cutoff = class_start + timedelta(minutes=LATE_GRACE_MINUTES)
            return datetime.now() > late_cutoff
    return False


def mark_attendance(student_id, subject_code):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)

        now = datetime.now()
        today = now.date()
        now_time = now.time().replace(microsecond=0)

        late = _is_late(subject_code, today)
        status = "Late" if late else "Present"

        # Prevent duplicate: update existing record (e.g. pre-marked Absent) instead of inserting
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
                SET attendance_time = %s, status = %s
                WHERE id = %s
                """,
                (now_time, status, existing["id"])
            )
        else:
            cursor.execute(
                """
                INSERT INTO attendance
                (student_id, subject_code, attendance_date, attendance_time, status)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (student_id, subject_code, today, now_time, status)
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
