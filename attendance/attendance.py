from datetime import datetime, timedelta
from database.db import get_connection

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


def mark_attendance(student_id, subject_code):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)

        now = datetime.now()
        today = now.date()
        now_time = now.time().replace(microsecond=0)

        # 1. Prevent duplicate attendance for the same subject today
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

        if cursor.fetchone():
            return False

        # 2. Check subject start_time to determine "Present" vs "Late"
        status = "Present"
        cursor.execute(
            """
            SELECT start_time
            FROM subjects
            WHERE subject_code = %s
            """,
            (subject_code,)
        )
        subject = cursor.fetchone()

        if subject and subject.get("start_time") is not None:
            class_start = _to_datetime_today(subject["start_time"], today)
            if class_start:
                late_cutoff = class_start + timedelta(minutes=LATE_GRACE_MINUTES)
                if now > late_cutoff:
                    status = "Late"

        # 3. Insert attendance record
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