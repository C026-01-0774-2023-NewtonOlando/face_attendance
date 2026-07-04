import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Student images
STUDENT_IMAGES = os.path.join(
    BASE_DIR,
    "static",
    "student_images"
)

# Embeddings folder
EMBEDDINGS_DIR = os.path.join(
    BASE_DIR,
    "recognition",
    "embeddings"
)

# MySQL Configuration (XAMPP)
MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = ""
MYSQL_DATABASE = "face_attendance_system"