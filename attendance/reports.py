from database.db import get_connection


def student_report(student_id):

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM attendance

        WHERE student_id=%s

        ORDER BY attendance_date DESC,
                 attendance_time DESC
        """,
        (student_id,)
    )

    report = cursor.fetchall()

    conn.close()

    return report