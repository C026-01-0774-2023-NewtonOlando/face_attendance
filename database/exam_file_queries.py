from database.db import get_connection


# =====================================
# SAVE EXAM
# =====================================
def save_exam(subject_code, exam_title, pdf_file, minimum_percentage):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""

        INSERT INTO exams
        (
            subject_code,
            exam_title,
            pdf_file,
            minimum_percentage
        )
        VALUES
        (
            %s,
            %s,
            %s,
            %s
        )

    """, (

        subject_code,
        exam_title,
        pdf_file,
        minimum_percentage

    ))

    conn.commit()
    conn.close()


# =====================================
# GET LATEST EXAM
# (Keep this if other pages still use it)
# =====================================
def get_latest_exam():

    conn = get_connection()

    cursor = conn.cursor(
        dictionary=True
    )

    cursor.execute("""

        SELECT *
        FROM exams
        ORDER BY id DESC
        LIMIT 1

    """)

    exam = cursor.fetchone()

    conn.close()

    return exam


# =====================================
# GET ALL EXAMS
# =====================================
def get_all_exams():

    conn = get_connection()

    cursor = conn.cursor(
        dictionary=True
    )

    cursor.execute("""

        SELECT *
        FROM exams
        ORDER BY subject_code ASC

    """)

    exams = cursor.fetchall()

    conn.close()

    return exams