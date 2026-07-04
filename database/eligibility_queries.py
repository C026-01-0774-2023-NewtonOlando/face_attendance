from database.attendance_queries import (
    get_attendance_percentage
)

from database.subject_queries import (
    get_all_subjects
)


# =====================================
# FULL STUDENT ELIGIBILITY REPORT
# (Used for Student Profile)
# =====================================

def check_student_eligibility(student_id):

    subjects = get_all_subjects()

    report = []

    for subject in subjects:

        percentage = get_attendance_percentage(

            student_id,

            subject["subject_code"]

        )

        eligible = percentage >= 70

        report.append({

            "subject_code":
            subject["subject_code"],

            "subject_name":
            subject["subject_name"],

            "percentage":
            round(percentage, 2),

            "eligible":
            eligible

        })

    return report


# =====================================
# CHECK ELIGIBILITY FOR ONE SUBJECT
# (Used for Exam Access)
# =====================================

def check_exam_eligibility(

    student_id,

    subject_code,

    minimum_percentage=70

):

    percentage = get_attendance_percentage(

        student_id,

        subject_code

    )

    return {

        "subject_code": subject_code,

        "attendance_percentage": round(

            percentage,

            2

        ),

        "required_percentage": minimum_percentage,

        "eligible": percentage >= minimum_percentage

    }