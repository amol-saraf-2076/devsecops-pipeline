import io
import unittest
from gate import decide, main


class Release(unittest.TestCase):
    def setUp(self):
        self.good = {"requests": 100, "errors": 0, "p95_ms": 499}

    def test_pass(self):
        self.assertEqual(decide([self.good]*3)["decision"], "promote")

    def test_hold(self):
        for override in (dict(requests=99), dict(errors=1), dict(p95_ms=500)):
            with self.subTest(override=override):
                self.assertEqual(decide([self.good, self.good, self.good | override])["decision"], "hold")

    def test_incomplete(self):
        for text in ("[]", "null", "bad JSON", "[{}, {}, {}]"):
            self.assertEqual(main(io.StringIO(text))[1], 2)

    def test_impossible(self):
        for override in (dict(errors=101), dict(requests=True), dict(p95_ms=-1)):
            with self.assertRaises(ValueError):
                decide([self.good | override]*3)
