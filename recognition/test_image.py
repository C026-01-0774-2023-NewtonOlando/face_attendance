import os
import face_recognition

folder = r"static/student_images/ST001"

for file in os.listdir(folder):

    path = os.path.join(folder, file)

    print("\nTesting:", file)

    try:

        image = face_recognition.load_image_file(path)

        encodings = face_recognition.face_encodings(image)

        print("Faces found:", len(encodings))

    except Exception as e:

        print("ERROR:", e)