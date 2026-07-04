import face_recognition
import cv2

img = cv2.imread("static/student_images/st001/IMG_20260218_003857.jpg")
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

faces = face_recognition.face_encodings(rgb)

print("faces:", len(faces))