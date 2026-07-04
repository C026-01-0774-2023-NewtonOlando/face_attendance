class AttendanceSession:

    def __init__(self):
        self.active = False
        self.subject = None

    def start(self, subject):
        self.active = True
        self.subject = subject
        print(f"Session started: {subject}")

    def stop(self):
        self.active = False
        self.subject = None
        print("Session stopped")

    def is_active(self):
        return self.active

    def get_subject(self):
        return self.subject


session = AttendanceSession()