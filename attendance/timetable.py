from database.subject_queries import get_current_subject


def current_subject():

    subject = get_current_subject()

    if subject is None:
        return None

    return subject


def current_subject_code():

    subject = get_current_subject()

    if subject is None:
        return None

    return subject["subject_code"]


def current_subject_name():

    subject = get_current_subject()

    if subject is None:
        return None

    return subject["subject_name"]