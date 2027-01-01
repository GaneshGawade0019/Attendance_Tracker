import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import calculations
import cli
import storage


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.tmpdir.name) / "attendance.json"

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_load_missing_returns_empty_dict(self):
        self.assertEqual(storage.load_data(self.data_file), {})

    def test_save_and_load_round_trip(self):
        sample = {"Math": [{"date": "2027-01-01", "present": True}]}
        storage.save_data(sample, self.data_file)
        self.assertEqual(storage.load_data(self.data_file), sample)

    def test_load_corrupt_json_raises_value_error(self):
        self.data_file.write_text("{not valid json", encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.load_data(self.data_file)

    def test_load_invalid_schema_raises_value_error(self):
        bad_payloads = [
            [],
            {"Math": "not-a-list"},
            {"Math": [{"date": "2027-01-01", "present": "yes"}]},
            {"Math": [{"present": True}]},
        ]
        for payload in bad_payloads:
            self.data_file.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(ValueError):
                storage.load_data(self.data_file)


class TestCalculations(unittest.TestCase):
    def test_find_subject_case_and_whitespace_insensitive(self):
        data = {"Data  Structures": []}
        self.assertEqual(calculations.find_subject(data, "data structures"), "Data  Structures")
        self.assertEqual(calculations.find_subject(data, "  Discrete   Math  "), "Discrete Math")

    def test_add_record(self):
        data = {}
        subject = calculations.add_record(data, "  math ", True, record_date="2027-01-01")
        self.assertEqual(subject, "math")
        calculations.add_record(data, "MATH", False, record_date="2027-01-02")
        self.assertEqual(
            data,
            {
                "math": [
                    {"date": "2027-01-01", "present": True},
                    {"date": "2027-01-02", "present": False},
                ]
            },
        )

    def test_compute_stats_zero_total(self):
        stats = calculations.compute_stats(0, 0)
        self.assertEqual(stats["percent"], 0.0)
        self.assertTrue(stats["is_safe"])
        self.assertEqual(stats["can_miss"], 0)
        self.assertEqual(stats["needed"], 0)

    def test_compute_stats_default_75(self):
        safe = calculations.compute_stats(4, 4, required_percent=75)
        self.assertTrue(safe["is_safe"])
        self.assertEqual(safe["can_miss"], 1)
        self.assertEqual(safe["needed"], 0)

        below = calculations.compute_stats(2, 4, required_percent=75)
        self.assertFalse(below["is_safe"])
        self.assertEqual(below["can_miss"], 0)
        self.assertEqual(below["needed"], 4)

    def test_compute_stats_custom_required_percent(self):
        # At 80% required: 4/4 -> can miss 1 (4/5 = 80%)
        safe = calculations.compute_stats(4, 4, required_percent=80)
        self.assertTrue(safe["is_safe"])
        self.assertEqual(safe["can_miss"], 1)

        # At 80% required: 3/5 (60%) -> need 5 more (8/10 = 80%)
        below = calculations.compute_stats(3, 5, required_percent=80)
        self.assertFalse(below["is_safe"])
        self.assertEqual(below["needed"], 5)

        # At 100% required: after missing 1, cannot reach 100%
        impossible = calculations.compute_stats(1, 2, required_percent=100)
        self.assertFalse(impossible["is_safe"])
        self.assertIsNone(impossible["needed"])

    def test_build_report(self):
        data = {
            "Math": [{"date": "2027-01-01", "present": True}] * 4,
            "Empty": [],
            "Physics": [
                {"date": "2027-01-01", "present": True},
                {"date": "2027-01-01", "present": False},
            ],
        }
        report = calculations.build_report(data, required_percent=75)
        self.assertEqual(report["overall"]["present"], 5)
        self.assertEqual(report["overall"]["total"], 6)
        self.assertTrue(report["overall"]["is_safe"])
        self.assertEqual(report["subjects"]["Empty"]["total"], 0)


class TestCLI(unittest.TestCase):
    def test_mark_today_prints_instructions_and_saves(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            data_file = Path(tmpdir) / "attendance.json"
            data = {}
            inputs = iter(["Math", "invalid", "y", "Physics", "n", ""])
            buf = io.StringIO()
            with patch("builtins.input", side_effect=inputs), redirect_stdout(buf):
                cli.mark_today(data, data_file)

            out = buf.getvalue()
            self.assertIn("Type the subject, then y (attended) or n (absent).", out)
            self.assertIn("Attendance saved.", out)
            self.assertEqual(len(storage.load_data(data_file)), 2)

    def test_main_handles_eof_and_report(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            data_file = Path(tmpdir) / "attendance.json"
            inputs = iter(["1", "Math", "y", "Physics", "n", "", "2", "3"])
            buf = io.StringIO()
            with patch("builtins.input", side_effect=inputs), redirect_stdout(buf):
                exit_code = cli.main(data_path=data_file)

            self.assertEqual(exit_code, 0)
            out = buf.getvalue()
            self.assertIn("Math: 1/1 = 100.0%", out)
            self.assertIn("Physics: 0/1 = 0.0%", out)
            self.assertIn("Overall: 1/2 = 50.0%", out)
            self.assertIn("Bye!", out)

    def test_main_handles_empty_subject_list_report(self):
        data = {"Empty": []}
        buf = io.StringIO()
        with redirect_stdout(buf):
            cli.show_report(data)
        out = buf.getvalue()
        self.assertIn("Empty: 0/0 (no lectures recorded)", out)
        self.assertIn("Overall: 0/0 (no lectures recorded)", out)


if __name__ == "__main__":
    unittest.main()
