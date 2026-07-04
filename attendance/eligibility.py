from database.attendance_queries import (
    get_student_classes,
    get_total_classes
)


def calculate_eligibility(student_id, subject_code):

    attended = get_student_classes(student_id, subject_code)
    total = get_total_classes(subject_code)

    if total == 0:
        return {
            "percentage": 0,
            "eligible": False
        }

    percentage = (attended / total) * 100

    return {
        "attended": attended,
        "total": total,
        "percentage": round(percentage, 2),
        "eligible": percentage >= 75
    }