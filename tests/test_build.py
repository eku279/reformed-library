import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from build import CHAPTERS, TAX, same_title, title_rules  # noqa: E402


class Topics(unittest.TestCase):
    def test_words_in_titles(self):
        topics = title_rules()
        self.assertEqual(topics("The Most High a Prayer-Hearing God (Psalm 65:2) | Jonathan Edwards", "en"), ["prayer"])
        self.assertEqual(topics("Marriage – Conflict Resolution", "en"), ["family"])
        self.assertEqual(topics("Молитва та страждання", "uk"), ["prayer", "suffering"])
        self.assertEqual(topics("Брати, любіть своїх дружин | Джон Пайпер", "uk"), ["family"])

    def test_words_that_only_look_right(self):
        topics = title_rules()
        for title, src in (("Mercy on Trial: The Son of David (Matthew 12:22–24)", "en"), ("From Elim to the Wilderness of Sin (Exodus 16:1–3)", "pod"),
                           ("Spiritual Marriage to Christ in His Personal Grace | John Owen", "pod"), ("Погляди тисячолітніх та людей часів скорботи", "uk"), ("Демонтаж риштувань", "uk")):
            self.assertEqual(topics(title, src), [], title)

    def test_every_rule_has_a_topic(self):
        ids = {t["id"] for t in json.loads((TAX / "topics.json").read_text(encoding="utf-8"))}
        self.assertLessEqual(set(json.loads((TAX / "title_topics.json").read_text(encoding="utf-8"))), ids)


class ByHand(unittest.TestCase):
    def test_labels_for_single_videos_are_real(self):
        topics = {t["id"] for t in json.loads((TAX / "topics.json").read_text(encoding="utf-8"))}
        for vid, row in json.loads((TAX / "videos.json").read_text(encoding="utf-8")).items():
            self.assertRegex(vid, r"^[\w-]{11}$")
            self.assertLessEqual(set(row), {"title", "topics", "refs", "lang"}, vid)
            self.assertLessEqual(set(row.get("topics", [])), topics, vid)
            for book, chapter, first, last in row.get("refs", []):
                self.assertTrue(1 <= chapter <= CHAPTERS[book - 1] and 0 <= first <= last, vid)

    def test_words_about_grief(self):
        topics = title_rules()
        self.assertEqual(topics("The Spiral of Grief and Faith | C. S. Lewis", "en"), ["grief"])
        self.assertEqual(topics("Змії у священних шатах: горе Христа лицемірній релігії (Матвія 23:29–33)", "uk"), [])


class SameTitle(unittest.TestCase):
    def test_video_goes_with_its_podcast(self):
        items = [{"src": "en", "t": "Grace: Free!"}, {"src": "en", "t": "Hope"}, {"src": "en", "t": "Grace free"}, {"src": "uk", "t": "Grace free"},
                 {"src": "en", "t": "Hope", "short": 1}, {"src": "pod", "t": "Grace, Free"}]
        self.assertEqual(same_title(items), {0: [2, 5]})


if __name__ == "__main__":
    unittest.main()
