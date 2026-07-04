import os
import cv2
import numpy as np

from recognition.encoder import FaceEncoder


encoder = FaceEncoder()

SOURCE_FOLDER = "static/student_images"

OUTPUT_FOLDER = "recognition/embeddings"

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)

for student_id in os.listdir(
    SOURCE_FOLDER
):

    student_path = os.path.join(
        SOURCE_FOLDER,
        student_id
    )

    if not os.path.isdir(
        student_path
    ):
        continue

    embeddings = []

    for image_file in os.listdir(
        student_path
    ):

        image_path = os.path.join(
            student_path,
            image_file
        )

        image = cv2.imread(
            image_path
        )

        if image is None:
            continue

        embedding = encoder.get_embedding(
            image
        )

        if embedding is not None:

            embeddings.append(
                embedding
            )

    if len(embeddings) == 0:
        continue

    avg_embedding = np.mean(
        embeddings,
        axis=0
    )

    np.save(

        os.path.join(
            OUTPUT_FOLDER,
            f"{student_id}.npy"
        ),

        avg_embedding

    )

    print(
        "Saved:",
        student_id
    )