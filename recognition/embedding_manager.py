import os
import numpy as np


class EmbeddingManager:

    def __init__(self, folder):

        self.folder = folder

        self.database = {}

    def load(self):

        self.database = {}

        print("\n===== LOADING EMBEDDINGS =====")

        if not os.path.exists(self.folder):

            print(
                "Embeddings folder missing"
            )

            return

        for file in os.listdir(
            self.folder
        ):

            if file.endswith(".npy"):

                student_id = file.replace(
                    ".npy",
                    ""
                )

                path = os.path.join(
                    self.folder,
                    file
                )

                self.database[
                    student_id
                ] = np.load(path)

                print(
                    "Loaded:",
                    student_id
                )

        print(
            "Total:",
            len(self.database)
        )

    def get(self):

        return self.database