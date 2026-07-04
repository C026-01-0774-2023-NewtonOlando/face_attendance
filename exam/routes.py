from attendance.eligibility import eligibility_details
from database.exam_queries import get_exam


def get_student_exam(student_id, subject_code):

    eligibility = eligibility_details(
        student_id,
        subject_code
    )

    exam = get_exam(subject_code)

    if exam is None:

        return {

            "success": False,

            "message": "No exam uploaded."

        }

    if not eligibility["eligible"]:

        return {

            "success": False,

            "message":
                f"Attendance is "
                f"{eligibility['attendance_percentage']}%. "
                f"Minimum required is 70%."

        }

    return {

        "success": True,

        "exam": exam,

        "eligibility": eligibility

    }