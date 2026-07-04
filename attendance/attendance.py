from datetime import datetime

from database.db import get_connection


def mark_attendance(
    student_id,
    subject_code
):

    conn = get_connection()

    cursor = conn.cursor()

    today = datetime.now().date()
    now_time = datetime.now().time()

    # Prevent duplicate attendance
    cursor.execute(
        """
        SELECT *
        FROM attendance
        WHERE
            student_id=%s
        AND
            subject_code=%s
        AND
            attendance_date=%s
        """,
        (
            student_id,
            subject_code,
            today
        )
    )

    existing = cursor.fetchone()

    if existing:

        conn.close()

        return False

    cursor.execute(
        """
        INSERT INTO attendance
        (
            student_id,
            subject_code,
            attendance_date,
            attendance_time,
            status
        )

        VALUES
        (%s,%s,%s,%s,%s)
        """,
        (
            student_id,
            subject_code,
            today,
            now_time,
            "Present"
        )
    )

    conn.commit()
    conn.close()

    return True