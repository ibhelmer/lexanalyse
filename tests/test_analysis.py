# Copyright 2026 Ib Helmer Nielsen
# SPDX-License-Identifier: Apache-2.0
import unittest
from analysis import frequencies, compare, percentages
from readers import decode_text

class AnalysisTests(unittest.TestCase):
    def test_unicode(self):
        self.assertEqual(frequencies("A a Æ ø a\u030a!"), {"a": 2, "æ": 1, "ø": 1, "å": 1})

    def test_symbols(self):
        self.assertEqual(frequencies("A !", "symbols"), {"a": 1, " ": 1, "!": 1})

    def test_percentages(self):
        self.assertEqual(percentages(frequencies("aabb")), {"a": 50, "b": 50})

    def test_distance(self):
        self.assertEqual(compare(frequencies("aaa"), frequencies("bbb")), 1)
        self.assertEqual(compare(frequencies("aaa"), frequencies("a")), 0)

    def test_encodings(self):
        for encoding in ("ascii", "utf-8-sig", "utf-16", "utf-32"):
            self.assertEqual(decode_text("hello".encode(encoding))[0], "hello")
        self.assertEqual(decode_text("æøå".encode("cp1252"), "cp1252")[0], "æøå")

if __name__ == "__main__":
    unittest.main()
