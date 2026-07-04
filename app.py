import base64
import numpy as np
import cv2
import os
from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    redirect,
    session,
    url_for,
    send_from_directory
)
from database.dashboard_queries import (
    get_subject_attendance_stats
)

# Recognition Import
from recognition.recognizer import FaceRecognizer

# Database Queries Imports
from database.db import get_connection
from database.exam_file_queries import (
    save_exam,
    get_latest_exam,
    get_all_exams
)
from database.eligibility_queries import check_student_eligibility
from database.student_queries import get_all_students
from database.attendance_queries import mark_attendance, get_all_attendance
from database.subject_queries import get_current_subject
from database.exam_queries import get_exam_status, enable_exam, disable_exam
from database.subject_queries import (
    get_all_subjects,
    add_subject,
    delete_subject,
    get_current_subject
)
# Middleware
from admin.auth import login_required

# Initialize App
app = Flask(__name__)
app.secret_key = "face_attendance_system"

# App Configurations
UPLOAD_FOLDER = os.path.join(
    os.getcwd(),
    "uploads",
    "exams"
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Ensure the upload folder exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# =====================================
# LOAD RECOGNIZER
# =====================================
recognizer = FaceRecognizer()


# =====================================
# HOME
# =====================================
@app.route("/")
def home():
    return render_template("index.html")

# =====================================
# STUDENT PAGE
# =====================================
@app.route("/student")
def student_portal():
    return render_template(
        "student_portal.html"
    )

# =====================================
# STUDENT DASHBOARD
# =====================================
@app.route("/student_dash")
def student_dashboard_home():
    return render_template(
        "student_dashboard.html"
    )

@app.route("/student/attendance")
def student_attendance():
    return render_template("student_attendance.html")

# =====================================
# STUDENT EXAM PAGE
# =====================================
@app.route(
    "/student_exam",
    methods=["GET", "POST"]
)
def student_exam_submit():
    if request.method == "POST":
        student_id = request.form.get(
            "student_id"
        )
        return redirect(
            f"/exam_portal/{student_id}"
        )
    return render_template(
        "student_exam.html"
    )


# =====================================
# ADMIN: VIEW/SEARCH STUDENTS LIST
# =====================================
@app.route("/students")
@login_required
def students():
    search = request.args.get(
        "search",
        ""
    )
    students_list = get_all_students()
    filtered_students = []

    for student in students_list:
        if (
            search.lower() in student["student_id"].lower()
            or search.lower() in student["full_name"].lower()
        ):
            report = check_student_eligibility(
                student["student_id"]
            )

            if len(report) > 0:
                average = sum(
                    item["percentage"]
                    for item in report
                ) / len(report)
            else:
                average = 0

            student["attendance_percentage"] = round(
                average,
                2
            )

            student["eligible"] = (
                average >= 70
            )

            filtered_students.append(
                student
            )

    return render_template(
        "students.html",
        students=filtered_students,
        search=search
    )


# =====================================
# ADMIN LOGIN
# =====================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "admin123":
            session["admin_logged_in"] = True
            return redirect("/admin/dashboard")

        return "Invalid Login"

    return render_template("admin_login.html")


# =====================================
# ADMIN LOGOUT
# =====================================
@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect("/admin/login")


# =====================================
# ADMIN DASHBOARD
# =====================================
@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    subject_stats = get_subject_attendance_stats()

    subject_labels = []
    subject_values = []

    for row in subject_stats:
        subject_labels.append(
            row["subject_code"]
        )
        subject_values.append(
            row["total_attendance"]
        )

    students_list = get_all_students()
    attendance_list = get_all_attendance()
    active_subject = get_current_subject()
    exam_enabled = get_exam_status()

    total_students = len(students_list)
    today_attendance = len(attendance_list)

    if active_subject:
        active_session = active_subject["subject_code"]
    else:
        active_session = "No Active Session"

    low_attendance_students = []
    eligible_students = 0
    not_eligible_students = 0
    total_percentage = 0
    highest_attendance = 0
    lowest_attendance = 100 if len(students_list) > 0 else 0

    for student in students_list:
        report = check_student_eligibility(
            student["student_id"]
        )

        if len(report) > 0:
            average = sum(
                item["percentage"]
                for item in report
            ) / len(report)
        else:
            average = 0

        average = round(average, 2)
        total_percentage += average

        if average > highest_attendance:
            highest_attendance = average

        if average < lowest_attendance:
            lowest_attendance = average

        if average >= 70:
            eligible_students += 1
        else:
            not_eligible_students += 1
            low_attendance_students.append({
                "student_id": student["student_id"],
                "full_name": student["full_name"],
                "percentage": average
            })

    if len(students_list) > 0:
        average_attendance = round(total_percentage / len(students_list), 2)
    else:
        average_attendance = 0

    return render_template(
        "admin_dashboard.html",
        subject_labels=subject_labels,
        subject_values=subject_values,
        average_attendance=average_attendance,
        highest_attendance=highest_attendance,
        lowest_attendance=lowest_attendance,
        low_attendance_students=low_attendance_students,
        eligible_students=eligible_students,
        not_eligible_students=not_eligible_students,
        students=students_list,
        total_students=total_students,
        today_attendance=today_attendance,
        active_session=active_session,
        exam_enabled=exam_enabled
    )


# =====================================
# ENABLE EXAM
# =====================================
@app.route("/admin/exam/on")
@login_required
def exam_on():
    enable_exam()
    return redirect("/admin/dashboard")


# =====================================
# DISABLE EXAM
# =====================================
@app.route("/admin/exam/off")
@login_required
def exam_off():
    disable_exam()
    return redirect("/admin/dashboard")


# =====================================
# LIVE FACE RECOGNITION
# =====================================
@app.route("/api/live_recognition", methods=["POST"])
def live_recognition():
    try:
        data = request.get_json()
        image_data = data.get("image")
        encoded = image_data.split(",")[1]
        image_bytes = base64.b64decode(encoded)
        np_array = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

        student_id, score = recognizer.recognize(frame)

        if student_id is None:
            return jsonify({"status": "no_face"})

        subject = get_current_subject()

        if not subject:
            return jsonify({
                "status": "no_active_class",
                "student_id": student_id,
                "score": float(score)
            })

        marked = mark_attendance(student_id, subject["subject_code"])

        if marked:
            return jsonify({
                "status": "attendance_marked",
                "student_id": student_id,
                "subject_code": subject["subject_code"],
                "subject_name": subject["subject_name"],
                "score": float(score)
            })

        return jsonify({
            "status": "already_marked",
            "student_id": student_id,
            "subject_code": subject["subject_code"],
            "subject_name": subject["subject_name"],
            "score": float(score)
        })

    except Exception as e:
        print(e)
        return jsonify({
            "status": "error",
            "message": str(e)
        })


# =====================================
# UPLOAD EXAM
# =====================================
@app.route("/admin/upload_exam", methods=["GET", "POST"])
@login_required
def upload_exam():
    if request.method == "POST":
        exam_title = request.form.get("exam_title")
        subject_code = request.form.get("subject_code")
        minimum_percentage = request.form.get("minimum_percentage")
        pdf = request.files.get("pdf_file")

        if pdf:
            filename = pdf.filename
            pdf.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO exams (subject_code, exam_title, pdf_file, minimum_percentage)
                VALUES (%s, %s, %s, %s)
            """, (subject_code, exam_title, filename, minimum_percentage))

            conn.commit()
            conn.close()

            return redirect("/admin/dashboard")

    return render_template("upload_exam.html")


# =====================================
# ELIGIBILITY REPORT
# =====================================
@app.route("/eligibility/<student_id>")
@login_required
def eligibility_report(student_id):
    report = check_student_eligibility(student_id)
    return render_template(
        "eligibility_report.html",
        student_id=student_id,
        report=report
    )

# =====================================
# EXAM PORTAL
# =====================================
@app.route("/exam_portal/<student_id>", methods=["GET"])
def exam_portal(student_id):

    # Check whether exams are enabled
    if not get_exam_status():

        return render_template(
            "student_exam.html",
            message="The administrator has not enabled any examination."
        )

    # Get every uploaded exam
    exams = get_all_exams()

    if len(exams) == 0:

        return render_template(
            "student_exam.html",
            message="No examinations have been uploaded."
        )

    from database.eligibility_queries import check_exam_eligibility

    exam_results = []

    for exam in exams:

        result = check_exam_eligibility(

            student_id,

            exam["subject_code"],

            exam["minimum_percentage"]

        )

        exam_results.append({

            "exam": exam,

            "eligible": result["eligible"],

            "attendance": result["attendance_percentage"],

            "required": result["required_percentage"]

        })

    return render_template(

        "exam_portal.html",

        student_id=student_id,

        exams=exam_results

    )

# =====================================
# STUDENT EXAM PORTAL (FIRST VERSION)
# =====================================
@app.route("/student/exam_status")
def student_exam_status():
    exam_enabled = get_exam_status()
    if not exam_enabled:
        return "Admin has not posted an exam yet."
    return render_template("student_exam_verification.html")

# =====================================
# DOWNLOAD PDF
# =====================================
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


# =====================================
# VIEW ATTENDANCE RECORDS
# =====================================
@app.route("/attendance")
@login_required
def attendance():
    records = get_all_attendance()
    return render_template("attendance.html", attendance=records)


# =====================================
# REGISTER STUDENT PAGE
# =====================================
@app.route("/register")
@login_required
def register():
    return render_template("register_student.html")

@app.route("/register_student", methods=["POST"])
@login_required
def register_student():
    try:
        student_id = request.form.get("student_id")
        full_name = request.form.get("full_name")
        course = request.form.get("course")
        year = request.form.get("year")

        images = request.files.getlist("images")

        upload_path = os.path.join("dataset", student_id)

        if not os.path.exists(upload_path):
            os.makedirs(upload_path)

        for i, img in enumerate(images):
            img_path = os.path.join(upload_path, f"{i}.jpg")
            img.save(img_path)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students (student_id, full_name, course, year)
            VALUES (%s, %s, %s, %s)
        """, (student_id, full_name, course, year))

        conn.commit()
        conn.close()

        return redirect("/students")

    except Exception as e:
        return f"Error: {str(e)}"


# =====================================
# SUBJECTS PAGE
# =====================================
@app.route("/admin/subjects")
@login_required
def subjects():
    subjects_list = get_all_subjects()
    return render_template(
        "subjects.html",
        subjects=subjects_list
    )


# =====================================
# ADD SUBJECT
# =====================================
@app.route("/admin/subjects/add", methods=["POST"])
@login_required
def add_subject_route():
    subject_code = request.form.get("subject_code")
    subject_name = request.form.get("subject_name")
    day_of_week = request.form.get("day_of_week")
    start_time = request.form.get("start_time")
    end_time = request.form.get("end_time")

    add_subject(
        subject_code,
        subject_name,
        day_of_week,
        start_time,
        end_time
    )
    return redirect("/admin/subjects")


# =====================================
# DELETE SUBJECT
# =====================================
@app.route("/admin/subjects/delete/<subject_code>")
@login_required
def delete_subject_route(subject_code):
    delete_subject(subject_code)
    return redirect("/admin/subjects")


# =====================================
# ATTENDANCE REPORT
# =====================================
@app.route("/attendance/report")
@login_required
def attendance_report():
    students_list = get_all_students()
    report = []

    for student in students_list:
        eligibility = check_student_eligibility(
            student["student_id"]
        )

        average = 0

        if len(eligibility) > 0:
            average = sum(
                item["percentage"]
                for item in eligibility
            ) / len(eligibility)

        report.append({
            "student_id": student["student_id"],
            "full_name": student["full_name"],
            "course": student["course"],
            "percentage": round(average, 2),
            "eligible": average >= 70
        })

    return render_template(
        "attendance_report.html",
        report=report
    )


# =====================================
# STUDENT PROFILE (MAIN ROUTE)
# =====================================
@app.route("/student/profile/<student_id>")
@login_required
def student_profile(student_id):
    try:
        students_list = get_all_students()
        selected_student = None

        for student in students_list:
            if student["student_id"] == student_id:
                selected_student = student
                break

        if not selected_student:
            return "Student not found", 404

        report = check_student_eligibility(student_id)

        if len(report) > 0:
            total = sum(item["percentage"] for item in report)
            overall_percentage = round(total / len(report), 2)
        else:
            overall_percentage = 0

        is_eligible = overall_percentage >= 70

        return render_template(
            "student_profile.html",
            student=selected_student,
            report=report,
            overall_percentage=overall_percentage,
            is_eligible=is_eligible
        )

    except Exception as e:
        print("Student profile error:", e)
        return "Internal Server Error", 500


# =====================================
# STUDENT PROFILE SHORT URL
# =====================================
@app.route("/student/<student_id>")
@login_required
def student_profile_short(student_id):
    return redirect(url_for("student_profile", student_id=student_id))

# =====================================
# STUDENT DASHBOARD SPECIFIC VIEW
# =====================================
@app.route("/student/dashboard/<student_id>")
def student_dashboard_view(student_id):
    from database.student_queries import get_student

    student = get_student(student_id)
    exam_enabled = get_exam_status()
    report = check_student_eligibility(student_id)
    eligible = False

    for item in report:
        if item["eligible"]:
            eligible = True
            break

    return render_template(
        "student_dashboard.html",
        student=student,
        exam_enabled=exam_enabled,
        eligible=eligible
    )

# =====================================
# STUDENT EXAM PAGE (SECOND VERSION)
# =====================================
@app.route(
    "/student/exam/check",
    methods=["GET", "POST"]
)
def student_exam_details():

    if request.method == "POST":

        student_id = request.form.get(
            "student_id"
        )

        return redirect(
            url_for(
                "exam_portal",
                student_id=student_id
            )
        )

    exam_enabled = get_exam_status()

    if not exam_enabled:

        return render_template(
            "student_exam.html",
            message="Admin has not enabled any exam."
        )

    exam = get_latest_exam()

    if not exam:

        return render_template(
            "student_exam.html",
            message="No exam has been uploaded yet."
        )

    return render_template(
        "student_exam_verification.html"
    )

# =====================================
# TEST ROUTE
# =====================================
@app.route("/test")
def test():
    return jsonify({"status": "running"})


# =====================================
# RUN APPLICATION
# =====================================
if __name__ == "__main__":
    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )