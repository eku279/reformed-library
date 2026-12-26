import copy
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import update  # noqa: E402

ITEMS = [
    {"id": "v1", "src": "en", "t": "Grace (John 1:16)", "date": "2026-03", "sec": 500},
    {"id": "v2", "src": "en", "t": "Old video", "date": "2025", "sec": 400},
    {"id": "s1", "src": "pod", "t": "Grace", "date": "2026-03-04", "sec": 2000},
    {"id": "s2", "src": "pod", "t": "Grace", "date": "2026-07-01", "sec": 2100},
]


class Merge(unittest.TestCase):
    def setUp(self):
        self.items = copy.deepcopy(ITEMS)

    def ids(self):
        return [i["id"] for i in self.items]

    def test_new_and_renamed_videos(self):
        update.merge_youtube(self.items, "en", {"v1": {"t": "Grace upon Grace (John 1:16)", "approx": "2026-02"}, "v3": {"t": "New", "approx": "2026-12-26", "sec": 9}}, complete=False)
        self.assertEqual(self.items[0]["t"], "Grace upon Grace (John 1:16)")
        self.assertEqual(self.items[0]["date"], "2026-03")
        self.assertEqual(self.ids(), ["v1", "v2", "s1", "s2", "v3"])

    def test_a_short_listing_never_deletes(self):
        update.merge_youtube(self.items, "en", {"v1": {"t": "Grace"}}, complete=True)
        self.assertIn("v2", self.ids())

    def test_removed_video_goes(self):
        self.items += [{"id": f"x{n}", "src": "en", "t": str(n), "date": "", "sec": 1} for n in range(98)]
        found = {i["id"]: {"t": i["t"]} for i in self.items if i["src"] == "en" and i["id"] != "v2"}
        update.merge_youtube(self.items, "en", found, complete=True)
        self.assertNotIn("v2", self.ids())
        self.assertIn("s1", self.ids())

    def test_episodes_with_the_same_title_match_by_date(self):
        feed = [{"guid": "g2", "t": "Grace", "date": "2026-07-01", "sec": 2100, "url": "u2"}, {"guid": "g1", "t": "Grace", "date": "2026-03-05", "sec": 2000, "url": "u1"},
                {"guid": "g3", "t": "Hope", "date": "2026-12-26", "sec": 1800, "url": "u3"}]
        update.merge_podcast(self.items, feed)
        self.assertEqual({i["id"]: i["guid"] for i in self.items if i["src"] == "pod"}, {"s1": "g1", "s2": "g2", "g3": "g3"})
        count = len(self.items)
        feed[2]["t"] = "Hope Renamed"
        update.merge_podcast(self.items, feed)
        self.assertEqual(len(self.items), count)
        self.assertEqual(self.items[-1]["t"], "Hope Renamed")

    def test_newest_episodes_survive_a_late_feed(self):
        self.items = [{"id": f"p{n}", "src": "pod", "t": f"Episode {n}", "date": "2026-01-01", "sec": 1, "guid": f"g{n}"} for n in range(100)]
        self.items += [{"id": "new", "src": "pod", "t": "Today", "date": "2026-12-26", "sec": 1}, {"id": "old", "src": "pod", "t": "Taken down", "date": "2026-02-01", "sec": 1}]
        feed = [{"guid": f"g{n}", "t": f"Episode {n}", "date": "2026-12-24" if n == 0 else "2026-01-01", "sec": 1, "url": ""} for n in range(100)]
        update.merge_podcast(self.items, feed)
        self.assertIn("new", self.ids())
        self.assertNotIn("old", self.ids())

    def test_podcast_copies_on_youtube(self):
        videos = {"y1": {"t": "Grace", "sec": 2101}, "y2": {"t": "Grace", "sec": 1999}}
        update.pair_podcast_videos(self.items, videos)
        self.assertEqual([i.get("yt") for i in self.items], [None, None, "y2", "y1"])
        update.pair_podcast_videos(self.items, {"y1": videos["y1"], "y9": {"t": "Other", "sec": 1}}, complete=True)
        self.assertEqual([i.get("yt") for i in self.items], [None, None, None, "y1"])


class Silence(unittest.TestCase):
    STATUS = {"en videos": "2026-12-26", "en playlists": "2026-12-20", "podcast feed": "2026-12-26"}

    def test_one_bad_day_is_normal(self):
        self.assertEqual(update.silent_sources(self.STATUS, date(2026, 12, 28)), [])

    def test_a_source_that_stops_is_reported(self):
        self.assertEqual(update.silent_sources({**self.STATUS, "podcast feed": "2026-12-29"}, date(2026, 12, 29)),
                         ["en videos: not read since 2026-12-26"])

    def test_playlists_get_two_sundays(self):
        self.assertEqual(update.silent_sources({"uk playlists": "2026-12-20"}, date(2027, 1, 3)), [])
        self.assertEqual(len(update.silent_sources({"uk playlists": "2026-12-20"}, date(2027, 1, 4))), 1)


class WholeRun(unittest.TestCase):
    """main() with pretend sources, in a temporary data folder."""

    def run_main(self, channel, feed, status, library=lambda src: {}, args=()):
        with tempfile.TemporaryDirectory() as tmp:
            data, output = Path(tmp), Path(tmp) / "output"
            (data / "items.json").write_text(json.dumps(ITEMS))
            (data / "playlists.json").write_text("{}")
            (data / "status.json").write_text(json.dumps(status))
            with patch.object(update, "DATA", data), patch.object(update, "problems", []) as problems, \
                    patch.object(update, "channel_items", channel), patch.object(update, "podcast", feed), \
                    patch.object(update, "library_items", library), patch.object(update, "channel_playlists", lambda src: {}), \
                    patch.object(update.time, "sleep"), patch.object(sys, "argv", ["update.py", *args]), \
                    patch.dict("os.environ", {"GITHUB_OUTPUT": str(output)}), redirect_stdout(StringIO()):
                update.main()
                self.saved = {i["id"] for i in json.loads((data / "items.json").read_text())}
                return json.loads((data / "status.json").read_text()), list(problems), output.read_text() if output.exists() else ""

    def feed(self):
        return [{"guid": "g1", "t": "Grace", "date": "2026-07-01", "sec": 2100, "url": ""}]

    def test_everything_works(self):
        status, problems, output = self.run_main(lambda src, limit: {"v1": {"t": "Grace"}}, self.feed, {"en videos": "2020-01-01"})
        self.assertEqual((status["en videos"], problems, output), (date.today().isoformat(), [], ""))

    def test_youtube_stops_but_the_podcast_goes_on(self):
        def blocked(src, limit):
            raise OSError("blocked")
        status, problems, output = self.run_main(blocked, self.feed, {"en videos": "2020-01-01"})
        self.assertEqual(status["podcast feed"], date.today().isoformat())
        self.assertEqual(len(problems), 3)
        self.assertIn("en videos: not read since 2020-01-01", output)

    def test_an_empty_list_is_a_problem(self):
        _, problems, _ = self.run_main(lambda src, limit: {}, self.feed, {})
        self.assertIn("en channel page: the list came back empty", problems)

    def test_unlisted_videos_are_listed_and_stay(self):
        public = lambda src, limit: {"v1": {"t": "Grace"}, "v2": {"t": "Old video"}} if src == "en" else {"y1": {"t": "Grace"}}  # noqa: E731
        hidden = lambda src: {"u1": {"t": "Unlisted (Psalm 132)", "sec": 300}} if src == "en" else {}  # noqa: E731
        for args in ((), ("--full",)):
            status, problems, _ = self.run_main(public, self.feed, {}, hidden, args)
            self.assertIn("u1", self.saved)
            self.assertEqual(status["en library"], date.today().isoformat())

    def test_nothing_is_removed_while_the_unlisted_list_is_silent(self):
        def blocked(src):
            raise OSError("blocked")
        many = {f"n{n}": {"t": f"New {n}"} for n in range(9)}
        public = lambda src, limit: many if src == "en" else {"y1": {"t": "Grace"}}  # noqa: E731
        self.run_main(public, self.feed, {}, lambda src: {}, ("--full",))
        self.assertNotIn("v2", self.saved)
        status, problems, output = self.run_main(public, self.feed, {"en library": "2020-01-01"}, blocked, ("--full",))
        self.assertIn("v2", self.saved)
        self.assertIn("en library: not read since 2020-01-01", output)


if __name__ == "__main__":
    unittest.main()
