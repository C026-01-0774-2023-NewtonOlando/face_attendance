from database.db import get_connection


def get_subject_attendance_stats():

    conn = get_connection()

    cursor = conn.cursor(
        dictionary=True
    )

    cursor.execute("""

        SELECT
            subject_code,
            COUNT(*) AS total_attendance

        FROM attendance

        GROUP BY subject_code

        ORDER BY total_attendance DESC

    """)

    rows = cursor.fetchall()

    conn.close()

    return rows