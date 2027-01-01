from datetime import date
from fractions import Fraction
import math

REQUIRED_PERCENT = 75


def normalize_subject(name):
    return " ".join(name.split())


def find_subject(data, name):
    cleaned = normalize_subject(name)
    for key in data:
        if normalize_subject(key).lower() == cleaned.lower():
            return key
    return cleaned


def add_record(data, name, present, record_date=None):
    subject = find_subject(data, name)
    if not subject:
        raise ValueError("Subject name cannot be empty.")
    if not isinstance(present, bool):
        raise ValueError("'present' must be a boolean.")
    day = record_date if record_date is not None else date.today().isoformat()
    data.setdefault(subject, []).append({"date": day, "present": present})
    return subject


def compute_stats(present, total, required_percent=REQUIRED_PERCENT):
    if total == 0:
        return {
            "present": 0,
            "total": 0,
            "percent": 0.0,
            "is_safe": True,
            "can_miss": 0,
            "needed": 0,
        }

    req = Fraction(str(required_percent))
    percent = (present / total) * 100
    is_safe = Fraction(present * 100) >= req * total

    if is_safe:
        can_miss = None if req == 0 else int((Fraction(present * 100) - req * total) // req)
        needed = 0
    else:
        can_miss = 0
        if req >= 100:
            needed = None
        else:
            needed = math.ceil((req * total - present * 100) / (100 - req))

    return {
        "present": present,
        "total": total,
        "percent": percent,
        "is_safe": is_safe,
        "can_miss": can_miss,
        "needed": needed,
    }


def build_report(data, required_percent=REQUIRED_PERCENT):
    subjects = {}
    total_all = 0
    present_all = 0

    for subject, records in data.items():
        total = len(records)
        present = sum(1 for r in records if r["present"])
        total_all += total
        present_all += present
        subjects[subject] = compute_stats(present, total, required_percent)

    return {
        "subjects": subjects,
        "overall": compute_stats(present_all, total_all, required_percent),
        "required_percent": required_percent,
    }
