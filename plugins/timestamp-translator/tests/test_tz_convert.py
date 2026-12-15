import os
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "timestamp-translator" / "scripts"
HOOK = Path(__file__).resolve().parents[1] / "hooks" / "session_context.py"
sys.path.insert(0, str(SCRIPTS))
from tz_convert import fmt, parse, resolve_zone  # noqa: E402


def convert(raw, tz="America/New_York"):
    zone, _ = resolve_zone(tz)
    dt, seconds = parse(raw)
    return fmt(dt, zone, seconds)


class Conversions(unittest.TestCase):
    def test_winter_est(self):
        self.assertEqual(convert("2026-12-15T15:30:00Z"), "(10:30:00 AM EST) 2026-12-15 15:30:00 UTC")

    def test_no_seconds_in_source(self):
        self.assertEqual(convert("2026-12-15 15:30"), "(10:30 AM EST) 2026-12-15 15:30 UTC")

    def test_summer_edt(self):
        self.assertEqual(convert("2026-07-04T18:05:09.123Z"), "(2:05:09 PM EDT) 2026-07-04 18:05:09 UTC")

    def test_crosses_midnight(self):
        self.assertEqual(convert("2026-12-15 03:10"), "(Mon Dec 14, 10:10 PM EST) 2026-12-15 03:10 UTC")

    def test_odd_fraction_digits(self):
        self.assertEqual(convert("2026-12-15T15:30:00.12Z"), "(10:30:00 AM EST) 2026-12-15 15:30:00 UTC")
        self.assertEqual(convert("2026-12-15T15:30:00.1234567Z"), "(10:30:00 AM EST) 2026-12-15 15:30:00 UTC")

    def test_epoch_seconds_and_ms(self):
        self.assertEqual(convert("1734276600"), "(10:30 AM EST) 2024-12-15 15:30 UTC")
        self.assertEqual(convert("1734276600123"), "(10:30:00 AM EST) 2024-12-15 15:30:00 UTC")

    def test_cloudwatch_format(self):
        self.assertEqual(convert("15/Dec/2026:02:30:00 +0000"), "(Mon Dec 14, 9:30:00 PM EST) 2026-12-15 02:30:00 UTC")

    def test_other_offset(self):
        self.assertEqual(convert("2026-12-15T10:30:00-05:00"), "(10:30:00 AM EST) 2026-12-15 15:30:00 UTC")

    def test_other_zone(self):
        self.assertEqual(convert("2026-12-15T15:30:00Z", "America/Denver"), "(8:30:00 AM MST) 2026-12-15 15:30:00 UTC")

    def test_dst_boundary(self):
        self.assertEqual(convert("2026-03-08T06:59Z"), "(1:59 AM EST) 2026-03-08 06:59 UTC")
        self.assertEqual(convert("2026-03-08T07:00Z"), "(3:00 AM EDT) 2026-03-08 07:00 UTC")

    def test_noon_and_midnight_hours(self):
        self.assertEqual(convert("2026-12-15T17:00Z"), "(12:00 PM EST) 2026-12-15 17:00 UTC")
        self.assertEqual(convert("2026-12-15T05:00Z"), "(12:00 AM EST) 2026-12-15 05:00 UTC")


class BadInput(unittest.TestCase):
    def test_bad_zone_falls_back(self):
        zone, warning = resolve_zone("America/Denvr")
        self.assertEqual(zone.key, "America/New_York")
        self.assertIn("Unknown time zone", warning)

    def test_unparseable(self):
        for raw in ["garbage", "2026-12-15T15:30:00Z garbage", "99999999999999"]:
            with self.assertRaises((ValueError, OverflowError, OSError)):
                parse(raw)

    def test_cli_reports_instead_of_crashing(self):
        out = subprocess.run([sys.executable, str(SCRIPTS / "tz_convert.py"), "--tz", "Bad/Zone", "garbage", "now"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 1)
        self.assertNotIn("Traceback", out.stderr)
        self.assertIn("could not parse", out.stderr)
        self.assertIn("UTC", out.stdout)


class Hook(unittest.TestCase):
    def test_hook_never_fails(self):
        env = dict(os.environ, TIMESTAMP_TZ="Bad/Zone")
        out = subprocess.run([sys.executable, str(HOOK)], capture_output=True, text=True, env=env)
        self.assertEqual(out.returncode, 0)
        self.assertNotIn("Traceback", out.stderr)
        self.assertIn("Unknown time zone", out.stdout)


if __name__ == "__main__":
    unittest.main()
