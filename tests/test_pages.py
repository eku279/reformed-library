import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import re
import tempfile

import pages  # noqa: E402
from pages import length, to_read  # noqa: E402
import build  # noqa: E402


class Length(unittest.TestCase):
    def test_minutes_and_hours(self):
        self.assertEqual([length({"n": n}, "en") for n in (20, 526, 3570, 3600, 4860)], ["1 min", "9 min", "1 h", "1 h", "1 h 21 min"])
        self.assertEqual(length({"n": 4860}, "uk"), "1 год 21 хв")

    def test_shorts_have_no_exact_length(self):
        self.assertEqual((length({"n": 0, "k": 1}, "en"), length({"n": 0, "k": 1}, "uk"), length({"n": 0}, "en")), ("under 3 min", "до 3 хв", ""))


class ToRead(unittest.TestCase):
    topics = build.load(build.TAX / "topics.json")
    pages = build.load(build.TAX / "site_pages.json")

    def test_every_topic_with_pages_exists(self):
        self.assertLessEqual(set(self.pages), {t["id"] for t in self.topics})

    def test_every_book_has_its_chapters(self):
        self.assertEqual((len(build.CHAPTERS), sum(build.CHAPTERS)), (66, 1189))

    def test_a_book_leads_to_its_first_chapter(self):
        self.assertIn('href="/chapters/1-john-1/en/"', to_read({}, "en", "book", 62, ["1 John", "1 Івана"]))
        self.assertIn('href="/chapters/song-of-songs-1/"', to_read({}, "uk", "book", 22, ["Song of Songs", "Пісня над піснями"]))


class Head(unittest.TestCase):
    def test_both_languages_point_to_each_other_and_to_themselves(self):
        keep = pages.SITE
        with tempfile.TemporaryDirectory() as folder:
            pages.SITE = Path(folder)
            try:
                for lang, here, other in (("en", "browse/en/book-john.html", "browse/uk/book-john.html"), ("uk", "browse/uk/book-john.html", "browse/en/book-john.html")):
                    pages.page(lang, 'John "3"', "About", "", here, other)
                    text = (Path(folder) / here).read_text(encoding="utf-8")
                    links = dict(re.findall(r'hreflang="(\w+)" href="([^"]+)"', text))
                    self.assertEqual(links, {lang: pages.URL + here, ("uk" if lang == "en" else "en"): pages.URL + other})
                    self.assertIn(f'<meta property="og:url" content="{pages.URL}{here}">', text)
                    self.assertIn('og:title" content="John &quot;3&quot;"', text)
            finally:
                pages.SITE = keep


if __name__ == "__main__":
    unittest.main()
