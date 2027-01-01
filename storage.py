import json
import os
import tempfile
from pathlib import Path

DEFAULT_DATA_FILE = Path(__file__).resolve().parent / "attendance.json"


def _validate_data(data):
    if not isinstance(data, dict):
        raise ValueError("Attendance data must be a JSON object mapping subjects to records.")

    for subject, records in data.items():
        if not isinstance(subject, str):
            raise ValueError(f"Subject name must be a string, got {type(subject).__name__}.")
        if not isinstance(records, list):
            raise ValueError(f"Records for '{subject}' must be a list.")
        for idx, record in enumerate(records):
            if not isinstance(record, dict):
                raise ValueError(f"Record #{idx} for '{subject}' must be an object.")
            if "date" not in record or not isinstance(record["date"], str):
                raise ValueError(f"Record #{idx} for '{subject}' is missing a string 'date'.")
            if "present" not in record or not isinstance(record["present"], bool):
                raise ValueError(f"Record #{idx} for '{subject}' is missing a boolean 'present'.")
    return data


def load_data(path=DEFAULT_DATA_FILE):
    path = Path(path)
    if not path.exists():
        return {}

    try:
        with path.open("r", encoding="utf-8") as f:
            raw = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Failed to parse attendance file '{path}': {exc}") from exc

    return _validate_data(raw)


def save_data(data, path=DEFAULT_DATA_FILE):
    path = Path(path)
    _validate_data(data)
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, tmp_path = tempfile.mkstemp(dir=path.parent, prefix=".attendance_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp_path, path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise
