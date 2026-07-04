import numpy as np


class FaceMatcher:

    def cosine_similarity(
        self,
        a,
        b
    ):

        return np.dot(a, b) / (
            np.linalg.norm(a)
            *
            np.linalg.norm(b)
        )

    def match(
        self,
        embedding,
        database
    ):

        best_student = None

        best_score = -1

        for student_id, saved_embedding in database.items():

            score = self.cosine_similarity(
                embedding,
                saved_embedding
            )

            print(
                student_id,
                round(score, 4)
            )

            if score > best_score:

                best_score = score
                best_student = student_id

        return best_student, best_score