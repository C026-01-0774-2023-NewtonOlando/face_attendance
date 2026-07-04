import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXAMS_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "exams"
)


def get_exam_pdf(subject_code):

    filename = f"{subject_code}.pdf"

    pdf_path = os.path.join(
        EXAMS_FOLDER,
        filename
    )

    if os.path.exists(pdf_path):
        return pdf_path

    return None