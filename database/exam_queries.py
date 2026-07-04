from database.db import get_connection


def get_exam_status():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT exam_enabled
        FROM exam_settings
        LIMIT 1
    """)

    row = cursor.fetchone()

    conn.close()

    if row:
        return row["exam_enabled"]

    return 0


def enable_exam():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE exam_settings
        SET exam_enabled = 1
        WHERE id = 1
    """)

    conn.commit()
    conn.close()


def disable_exam():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE exam_settings
        SET exam_enabled = 0
        WHERE id = 1
    """)

    conn.commit()
    conn.close()