from datetime import datetime, date, time, timedelta
from database.db import get_connection
from database.attendance_queries import get_student_classes

# Set this to the start date of your current semester (YYYY, M, D)
SEMESTER_START_DATE = date(2026, 9, 1)

DAY_MAP = {
    "monday": 0, "mon": 0,
    "tuesday": 1, "tue": 1,
    "wednesday": 2, "wed": 2,
    "thursday": 3, "thu": 3,
    "friday": 4, "fri": 4,
    "saturday": 5, "sat": 5,
    "sunday": 6, "sun": 6,
}


def _to_time(val):
    """Safely converts MySQL TIME (timedelta), str, or datetime.time to a time object."""
    if isinstance(val, time):
        return val
    if isinstance(val, timedelta):
        total_seconds = int(val.total_seconds())
        hours = (total_seconds // 3600) % 24
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        return time(hours, minutes, seconds)
    if isinstance(val, str):
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                return datetime.strptime(val.strip(), fmt).time()
            except ValueError:
                continue
    return time(0, 0)


def get_subject_schedule(subject_code):
    """Fetches the weekly schedule for a subject from the database."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT subject_code, day_of_week, start_time, end_time
        FROM subjects
        WHERE subject_code = %s
    """, (subject_code,))
    subject = cursor.fetchone()
    conn.close()
    return subject


def count_weekly_sessions(day_of_week, start_time, end_time, start_date=SEMESTER_START_DATE):
    """
    Counts how many scheduled weekly classes have elapsed from start_date up to RIGHT NOW.
    Also detects if the class is currently LIVE in real time.
    """
    now = datetime.now()
    today = now.date()
    current_time = now.time()

    target_weekday = DAY_MAP.get(str(day_of_week).strip().lower())
    if target_weekday is None:
        return 0, False

    start_t = _to_time(start_time)
    end_t = _to_time(end_time)

    # Find the first occurrence of target_weekday on or after start_date
    days_ahead = (target_weekday - start_date.weekday()) % 7
    first_class_date = start_date + timedelta(days=days_ahead)

    if first_class_date > today:
        return 0, False

    # Count all weekly occurrences up to today
    total_weeks = ((today - first_class_date).days // 7) + 1
    is_live = False

    # If today is the scheduled class day, check real-time clock
    if today.weekday() == target_weekday:
        if current_time < start_t:
            # Today's class hasn't started yet -> don't count it yet
            total_weeks -= 1
        elif start_t <= current_time <= end_t:
            # Class is happening right now
            is_live = True

    return max(0, total_weeks), is_live


def calculate_eligibility(student_id, subject_code, required_percentage=75):
    attended = get_student_classes(student_id, subject_code)
    schedule = get_subject_schedule(subject_code)

    if not schedule:
        return {
            "attended": attended,
            "total": 0,
            "missed": 0,
            "percentage": 0.0,
            "eligible": False,
            "is_live": False,
            "classes_needed": 0,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    scheduled_total, is_live = count_weekly_sessions(
        schedule["day_of_week"],
        schedule["start_time"],
        schedule["end_time"]
    )

    # Ensure total is never less than attended (e.g., if a makeup class was held)
    total = max(scheduled_total, attended)

    if total == 0:
        return {
            "attended": 0,
            "total": 0,
            "missed": 0,
            "percentage": 0.0,
            "eligible": False,
            "is_live": is_live,
            "classes_needed": 0,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    missed = max(0, total - attended)
    percentage = round((attended / total) * 100, 2)
    eligible = percentage >= required_percentage

    # Real-time recovery calculator: how many consecutive upcoming classes needed to reach threshold
    classes_needed = 0
    if not eligible and required_percentage < 100:
        # Solve: (attended + x) / (total + x) >= required_percentage / 100
        req = required_percentage / 100.0
        needed = ((req * total) - attended) / (1 - req)
        classes_needed = max(0, int(needed) + (1 if needed % 1 > 0 else 0))

    return {
        "attended": attended,
        "total": total,
        "missed": missed,
        "percentage": percentage,
        "eligible": eligible,
        "is_live": is_live,
        "classes_needed": classes_needed,
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }