import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from pages import length  # noqa: E402


class Length(unittest.TestCase):
    def test_minutes_and_hours(self):
        self.assertEqual([length({"n": n}, "en") for n in (20, 526, 3570, 3600, 4860)], ["1 min", "9 min", "1 h", "1 h", "1 h 21 min"])
        self.assertEqual(length({"n": 4860}, "uk"), "1 год 21 хв")

    def test_shorts_have_no_exact_length(self):
        self.assertEqual((length({"n": 0, "k": 1}, "en"), length({"n": 0, "k": 1}, "uk"), length({"n": 0}, "en")), ("under 3 min", "до 3 хв", ""))


if __name__ == "__main__":
    unittest.main()
