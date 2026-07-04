from database.db import get_connection


def add_student(student_id, full_name, course, year):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (student_id, full_name, course, year)
        VALUES (%s, %s, %s, %s)
    """, (student_id, full_name, course, year))

    conn.commit()
    conn.close()


def get_all_students():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows