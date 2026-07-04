from database.proctor_queries import add_log


class ExamProctor:

    def log_face_missing(self, student_id, subject_code):

        add_log(
            student_id,
            subject_code,
            "FACE_NOT_VISIBLE",
            "Face could not be detected."
        )

    def log_multiple_faces(self, student_id, subject_code):

        add_log(
            student_id,
            subject_code,
            "MULTIPLE_FACES",
            "Multiple faces detected."
        )

    def log_tab_switch(self, student_id, subject_code):

        add_log(
            student_id,
            subject_code,
            "TAB_SWITCH",
            "Browser tab changed."
        )

    def log_camera_off(self, student_id, subject_code):

        add_log(
            student_id,
            subject_code,
            "CAMERA_OFF",
            "Camera unavailable."
        )


proctor = ExamProctor()