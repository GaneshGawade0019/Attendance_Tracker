# Attendance Tracker

A simple command-line attendance tracker that records lectures and calculates whether you meet your required attendance percentage (default: 75%).

## File Structure

- `attendece_tracker_collage.py` — Entrypoint script that launches the CLI (`cli.main()`).
- `cli.py` — Interactive terminal UI for marking today's lectures and viewing attendance reports.
- `calculations.py` — Pure domain and math logic (subject normalization/lookup, record creation, and attendance threshold calculations).
- `storage.py` — JSON persistence layer with module-relative default path (`attendance.json`), schema validation, UTF-8 encoding, and atomic writes.
- `tests/test_tracker.py` — Unit tests covering storage validation, calculation edge cases, and temp-file CLI flows.

## Running the Tracker

From the `Attendance_Tracker` directory:

```bash
python attendece_tracker_collage.py
```

Or directly via the CLI module:

```bash
python cli.py
```

Records are saved to `attendance.json` in the `Attendance_Tracker` directory.

## Running Tests

```bash
python tests/test_tracker.py -v
```

All tests use temporary directories and files, so your real `attendance.json` is never modified.
