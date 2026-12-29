"""Tests: einmalige Wiederholung vorübergehender Fehler einer Teil-Quelle (base._fetch_retry)."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fetch import base, common  # noqa: E402
from fetch.common import SourceError  # noqa: E402


class FakePart:
    def __init__(self, errors):
        self.name, self.errors, self.calls = "X", list(errors), 0

    def fetch(self, ctx):
        self.calls += 1
        if self.errors:
            raise self.errors.pop(0)
        return [{"id": "x-1"}]


class RetryTest(unittest.TestCase):
    def setUp(self):
        self._pause, base.RETRY_PAUSE_S = base.RETRY_PAUSE_S, 0

    def tearDown(self):
        base.RETRY_PAUSE_S = self._pause

    def test_transient_error_retried_once(self):
        p = FakePart([SourceError("Netzfehler bei https://x")])
        self.assertEqual(base._fetch_retry(p, None), [{"id": "x-1"}])
        self.assertEqual(p.calls, 2)

    def test_http_4xx_not_retried(self):
        p = FakePart([SourceError("HTTP 403 bei https://x")])
        with self.assertRaises(SourceError):
            base._fetch_retry(p, None)
        self.assertEqual(p.calls, 1)

    def test_http_429_retried_once(self):  # „zu viele Anfragen“ ist vorübergehend
        p = FakePart([SourceError("HTTP 429 bei https://x")])
        self.assertEqual(base._fetch_retry(p, None), [{"id": "x-1"}])

    def test_second_failure_raises(self):
        p = FakePart([TimeoutError("a"), TimeoutError("b")])
        with self.assertRaises(TimeoutError):
            base._fetch_retry(p, None)
        self.assertEqual(p.calls, 2)


class Wartezeit(unittest.TestCase):
    def test_server_bestimmt_die_wartezeit(self):
        for angabe, erwartet in (("7", 7), ("3600", common.MAX_WARTEN_S), (None, 3), ("Wed, 30 Dec 2026 07:28:00 GMT", 3)):
            with self.subTest(angabe):
                self.assertEqual(common.wartezeit(angabe, 3), erwartet)


if __name__ == "__main__":
    unittest.main()
