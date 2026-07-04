import os
import numpy as np
import cv2

from recognition.encoder import FaceEncoder

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STUDENT_IMAGES = os.path.join(
    BASE_DIR,
    "static",
    "student_images"
)

EMBEDDINGS_DIR = os.path.join(
    BASE_DIR,
    "recognition",
    "embeddings"
)

os.makedirs(EMBEDDINGS_DIR, exist_ok=True)

encoder = FaceEncoder()


def enroll_student(student_folder):

    student_id = os.path.basename(student_folder)

    embeddings = []

    for filename in os.listdir(student_folder):

        if not filename.lower().endswith(
            (".jpg", ".jpeg", ".png")
        ):
            continue

        image_path = os.path.join(
            student_folder,
            filename
        )

        image = cv2.imread(image_path)

        if image is None:
            continue

        embedding = encoder.get_embedding(image)

        if embedding is not None:
            embeddings.append(embedding)

    if len(embeddings) == 0:

        print(f"No valid face found for {student_id}")
        return

    average_embedding = np.mean(
        embeddings,
        axis=0
    )

    save_path = os.path.join(
        EMBEDDINGS_DIR,
        f"{student_id}.npy"
    )

    np.save(
        save_path,
        average_embedding
    )

    print(f"Saved embedding -> {student_id}")


def enroll_all():

    for folder in os.listdir(STUDENT_IMAGES):

        full_path = os.path.join(
            STUDENT_IMAGES,
            folder
        )

        if os.path.isdir(full_path):
            enroll_student(full_path)


if __name__ == "__main__":

    enroll_all()

    print("Enrollment complete.")