from attendance.exam_eligibility import (
    check_exam_eligibility
)

from exams.pdf_loader import (
    get_exam_pdf
)


def open_exam(
    student_id,
    subject_code
):

    result = check_exam_eligibility(
        student_id,
        subject_code
    )

    if not result["eligible"]:

        return {

            "success": False,

            "message":
            f"""
            Not Eligible

            Attendance:

            {result['attendance_percentage']}%
            """

        }

    pdf = get_exam_pdf(
        subject_code
    )

    if pdf is None:

        return {

            "success": False,

            "message":
            "PDF not found"

        }

    return {

        "success": True,

        "pdf": pdf,

        "attendance":
        result[
            "attendance_percentage"
        ]

    }