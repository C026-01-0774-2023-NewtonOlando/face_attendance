from database.db import get_connection


def calculate_percentage(
    student_id,
    subject_code
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(DISTINCT attendance_date)

        FROM attendance

        WHERE subject_code=%s
        """,
        (subject_code,)
    )

    total_classes = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)

        FROM attendance

        WHERE

        student_id=%s

        AND

        subject_code=%s

        AND

        status='Present'
        """,
        (
            student_id,
            subject_code
        )
    )

    attended = cursor.fetchone()[0]

    conn.close()

    if total_classes == 0:
        return 0

    percentage = (
        attended /
        total_classes
    ) * 100

    return round(
        percentage,
        2
    )
