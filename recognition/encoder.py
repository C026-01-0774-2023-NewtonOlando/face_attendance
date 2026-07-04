from insightface.app import FaceAnalysis


class FaceEncoder:

    def __init__(self):

        self.app = FaceAnalysis(
            name="buffalo_l"
        )

        self.app.prepare(
            ctx_id=0,
            det_size=(640, 640)
        )

    def get_face(self, frame):

        faces = self.app.get(frame)

        if len(faces) == 0:
            return None

        return faces[0]

    def get_embedding(self, frame):

        face = self.get_face(frame)

        if face is None:
            return None

        return face.embedding