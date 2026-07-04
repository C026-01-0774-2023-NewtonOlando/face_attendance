from attendance.percentage import (
    calculate_percentage
)


def check_exam_eligibility(
    student_id,
    subject_code
):

    percentage = calculate_percentage(
        student_id,
        subject_code
    )

    return {

        "student_id": student_id,

        "subject_code": subject_code,

        "attendance_percentage":
            percentage,

        "eligible":
            percentage >= 70

    }