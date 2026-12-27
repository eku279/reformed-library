import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from refs import book_of_playlist, find_refs  # noqa: E402


class Refs(unittest.TestCase):
    CASES = {
        "The Bitter Harvest of a Foolish Son (Proverbs 17:25)": [[20, 17, 25, 25]],
        "Shall I Not Drink It? (John 18:1-11)": [[43, 18, 1, 11]],
        "Христова радість у нас (Івана 15:11)": [[43, 15, 11, 11]],
        "Тигель утіхи (2 Коринтян 1:3–11)": [[47, 1, 3, 11]],
        "The Fool Said in His Heart (Psalm 14) | Charles Spurgeon": [[19, 14, 0, 0]],
        "Нагодування п’яти тисяч (Івана 5–6) | Д. А. Карсон": [[43, 5, 0, 0], [43, 6, 0, 0]],
        "God Is Love (1 John 4:8)": [[62, 4, 8, 8]],
        "Begotten, Not Made (John 1:24–2:3)": [[43, 1, 24, 999], [43, 2, 1, 3]],
        "Sin’s Spread (Genesis 3:1–5:2)": [[1, 3, 1, 999], [1, 4, 0, 0], [1, 5, 1, 2]],
        "Contend for the Faith (Jude 3)": [[65, 1, 3, 3]],
        "Hope and Holiness in Suffering (1 Peter)": [[60, 0, 0, 0]],
        "David and the Coming King (1–2 Samuel) | Thomas R. Schreiner": [[9, 0, 0, 0], [10, 0, 0, 0]],
        "Life Dominating Patterns of Sin (Part 2)": [],
        "Provision for 2026": [],
    }

    def test_titles(self):
        for title, expected in self.CASES.items():
            with self.subTest(title):
                self.assertEqual(find_refs(title), expected)

    def test_the_same_examples_as_the_search_box(self):
        for title, *places in json.loads((Path(__file__).parent / "refs.json").read_text(encoding="utf-8")):
            with self.subTest(title):
                self.assertEqual(find_refs(title), places)

    def test_playlists(self):
        for title, book in {"Genesis": 1, "Євангеліє від Івана": 43, "До филип’ян": 50, "1-ше до коринтян": 46,
                            "2-ге послання Івана": 63, "Послання Якова": 59, "John Piper": 0, "Prayer": 0}.items():
            with self.subTest(title):
                self.assertEqual(book_of_playlist(title), book)


if __name__ == "__main__":
    unittest.main()
