"""Look for new, renamed and removed videos and episodes, and update data/.

    python scripts/update.py           # daily: newest items only
    python scripts/update.py --full    # weekly: every video, episode and playlist

No account or API key is needed. It reads the public channel pages (through yt-dlp) and
the public podcast feed.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

from refs import ROOT

DATA = ROOT / "data"
CHANNELS = {
    "en": ("UC3roilJTBSLPqlpRUzZQ8Fw", "en"),
    "uk": ("UCKXaV8ULzpeEzRIT9ZKHymg", "uk"),
    "pod": ("UCRIqUD2NaixTu1o5Fbhdorg", "en"),   # Reformed Thinking on YouTube: same episodes as the podcast
}
# Unlisted videos don't show on a channel page, so each channel keeps them in one playlist
# (itself unlisted) that this script reads as well.
LIBRARY_PLAYLISTS = {
    "en": "PLV21O3dDx4eU",
    "uk": "PLQpc9tY9FVcQ",
}
PODCAST_FEED = "https://anchor.fm/s/e2555be4/podcast/rss"
HIDDEN_PLAYLISTS = {"To Be Watched"}
ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"

problems = []

# Days a source may stay unread before the run is marked as failed, so that GitHub emails the owner.
# One bad day is normal; the playlists are only read on Sundays.
PATIENCE = {"videos": 3, "library": 3, "playlists": 15, "feed": 3}


def attempt(name, fn, *args):
    """Run one source; a failure is reported but doesn't stop the others."""
    for wait in (5, 20, None):
        try:
            return fn(*args)
        except Exception as err:  # noqa: BLE001
            if wait is None:
                problems.append(f"{name}: {err}")
                return None
            time.sleep(wait)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "reformed-library (+https://github.com/eku279/reformed-library)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def key(title):
    return re.sub(r"\W+", "", title.lower())


def clean(title):
    return re.sub(r"[\u200b-\u200d\ufeff]", "", title or "").strip()


def secure(link):
    link = (link or "").strip()
    return link if link.startswith("https://") else ""


def seconds(text):
    total = 0
    for part in (text or "0").split(":"):
        total = total * 60 + int(float(part or 0))
    return total


# ---------- sources ----------
def listing(url, lang="en", limit=None):
    import yt_dlp

    opts = {"extract_flat": "in_playlist", "quiet": True, "no_warnings": True, "skip_download": True,
            "extractor_args": {"youtube": {"lang": [lang]}, "youtubetab": {"approximate_date": [""]}}}
    if limit:
        opts["playlistend"] = limit
    with yt_dlp.YoutubeDL(opts) as ydl:
        return [e for e in ydl.extract_info(url, download=False)["entries"] if e and e.get("id")]


def playlist_items(playlist, lang, limit=None, short=False):
    """The videos of one playlist: title in the channel's language, length and rough date."""
    url = f"https://www.youtube.com/playlist?list={playlist}"
    entries = listing(url, "en", limit)
    titles = {e["id"]: e["title"] for e in listing(url, lang, limit)} if lang != "en" else {}
    out = {}
    for e in entries:
        stamp = e.get("timestamp")
        row = {"t": clean(titles.get(e["id"]) or e["title"]), "sec": int(e.get("duration") or 0), "short": short}
        if stamp:
            row["approx"] = rough_date(datetime.fromtimestamp(stamp, timezone.utc).date())
        if titles and clean(e["title"]) != row["t"]:
            row["en"] = clean(e["title"]).rstrip(".")
        if row["t"] and row["t"] not in ("[Private video]", "[Deleted video]"):
            out[e["id"]] = row
    return out


def channel_items(src, limit):
    """Every public video (or the newest `limit`), with Shorts marked."""
    channel, lang = CHANNELS[src]
    out = playlist_items(f"UULF{channel[2:]}", lang, limit)
    try:
        out |= playlist_items(f"UUSH{channel[2:]}", lang, limit, short=True)
    except Exception:        # a channel without Shorts has no Shorts list
        pass
    return out


def library_items(src):
    """The unlisted videos. New ones are added at the end, so the whole playlist is read each time."""
    return playlist_items(LIBRARY_PLAYLISTS[src], CHANNELS[src][1])


def rough_date(d):
    """YouTube only says "3 weeks ago", so keep no more detail than that."""
    days = (date.today() - d).days
    return d.isoformat() if days < 14 else d.isoformat()[:7] if days < 360 else d.isoformat()[:4]


def podcast():
    out = []
    for item in ET.fromstring(get(PODCAST_FEED)).iter("item"):
        out.append({"guid": item.findtext("guid", "").strip(), "t": clean(item.findtext("title")),
                    "date": parsedate_to_datetime(item.findtext("pubDate")).date().isoformat(),
                    "sec": seconds(item.findtext(f"{ITUNES}duration")), "url": secure(item.findtext("link"))})
    if not out:
        raise ValueError("empty podcast feed")
    return out


def channel_playlists(src):
    channel, lang = CHANNELS[src]
    out = {}
    for pl in listing(f"https://www.youtube.com/channel/{channel}/playlists", lang):
        if pl["title"] in HIDDEN_PLAYLISTS:
            continue
        videos = [e["id"] for e in listing(f"https://www.youtube.com/playlist?list={pl['id']}", "en")]
        out[pl["id"]] = {"ch": src, "title": pl["title"], "videos": videos}
        time.sleep(0.3)
    return out


# ---------- merging ----------
def merge_youtube(items, src, found, complete):
    known = {i["id"]: i for i in items if i["src"] == src}
    for vid, new in found.items():
        it = known.get(vid)
        if it is None:
            it = {"id": vid, "src": src, "t": new["t"], "date": new.get("approx", ""), "sec": new.get("sec", 0)}
            items.append(it)
            print(f"+ {src}: {new['t']}")
        it["t"] = new["t"]
        if not it.get("date"):
            it["date"] = new.get("approx", "")
        if new.get("sec"):
            it["sec"] = new["sec"]
        if new.get("short"):
            it["short"] = 1
        if new.get("en"):
            it["en"] = new["en"]
    if complete and len(found) >= 0.97 * len(known):
        gone = {v for v in known if v not in found}
        for vid in gone:
            print(f"- {src}: {known[vid]['t']}")
        items[:] = [i for i in items if not (i["src"] == src and i["id"] in gone)]


def merge_podcast(items, episodes):
    known = [i for i in items if i["src"] == "pod"]
    by_guid = {i["guid"]: i for i in known if i.get("guid")}
    by_title = defaultdict(list)
    for i in known:
        if not i.get("guid"):
            by_title[key(i["t"])].append(i)
    seen = set()
    for ep in episodes:
        it = by_guid.get(ep["guid"])
        if it is None and by_title[key(ep["t"])]:
            same = by_title[key(ep["t"])]
            it = min(same, key=lambda i: abs((date.fromisoformat(i["date"]) - date.fromisoformat(ep["date"])).days))
            same.remove(it)
            it["guid"] = ep["guid"]
        if it is None:
            it = {"id": ep["guid"], "src": "pod", "t": ep["t"], "date": ep["date"], "sec": ep["sec"], "url": ep["url"] or "https://open.spotify.com/show/49UYop2J7Fdy6mzrbVuedX", "guid": ep["guid"]}
            items.append(it)
            print(f"+ podcast: {ep['t']} {ep['url']}")
        it["t"] = ep["t"]
        if abs(ep["sec"] - it["sec"]) > 5 and ep["sec"]:      # the two sources round differently
            it["sec"] = ep["sec"]
        seen.add(id(it))
    # The feed can run a day or two behind Spotify, so an episode newer than the feed is not "gone".
    newest = max(ep["date"] for ep in episodes)
    limit = (date.fromisoformat(newest) - timedelta(days=3)).isoformat()
    if len(episodes) >= 0.97 * len(known):
        gone = {id(i) for i in known if id(i) not in seen and i["date"] < limit}
        for i in known:
            if id(i) in gone:
                print(f"- podcast: {i['t']}")
        items[:] = [i for i in items if id(i) not in gone]


def pair_podcast_videos(items, videos, complete=False):
    """Give each episode the YouTube copy with the same title (and the closest length, if several share it)."""
    if complete and len(videos) >= 0.97 * sum("yt" in i for i in items):
        for i in items:
            if i.get("yt") and i["yt"] not in videos:      # the copy was taken down
                del i["yt"]
    taken = {i["yt"] for i in items if i.get("yt")}
    free = defaultdict(list)
    for vid, v in videos.items():
        if vid not in taken:
            free[key(v["t"])].append(vid)
    for i in items:
        if i["src"] == "pod" and not i.get("yt") and free[key(i["t"])]:
            same = free[key(i["t"])]
            i["yt"] = min(same, key=lambda v: abs(videos[v].get("sec", 0) - i["sec"]))
            same.remove(i["yt"])


def silent_sources(status, today):
    """Sources that nobody could read for too long. `status` holds the last good day of each."""
    out = []
    for name, last in sorted(status.items()):
        days = (today - date.fromisoformat(last)).days
        if days >= PATIENCE[name.split()[-1]]:
            out.append(f"{name}: not read since {last}")
    return out


def save(items, playlists):
    order = {"en": 0, "uk": 1, "pod": 2}
    items.sort(key=lambda i: i.get("date", ""), reverse=True)
    items.sort(key=lambda i: (order[i["src"]], bool(i.get("short"))))
    line = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))  # noqa: E731
    (DATA / "items.json").write_text("[\n" + ",\n".join(map(line, items)) + "\n]\n", encoding="utf-8")
    (DATA / "playlists.json").write_text(
        "{\n" + ",\n".join(f"{line(k)}:{line(v)}" for k, v in playlists.items()) + "\n}\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true")
    full = ap.parse_args().full
    items = json.loads((DATA / "items.json").read_text(encoding="utf-8"))
    playlists = json.loads((DATA / "playlists.json").read_text(encoding="utf-8"))
    status_file = DATA / "status.json"
    status = json.loads(status_file.read_text(encoding="utf-8")) if status_file.exists() else {}
    today = date.today()
    for name in [f"{src} {what}" for src in CHANNELS for what in ("videos", "playlists")] + [f"{src} library" for src in LIBRARY_PLAYLISTS] + ["podcast feed"]:
        status.setdefault(name, today.isoformat())
    before = len(items)
    worked, pod_videos = 0, {}

    for src in CHANNELS:
        found = attempt(f"{src} channel page", channel_items, src, None if full else 60)
        if not found:
            if found is not None:
                problems.append(f"{src} channel page: the list came back empty")
            continue
        worked += 1
        status[f"{src} videos"] = today.isoformat()
        if src == "pod":
            pod_videos = found
        else:
            hidden = attempt(f"{src} library playlist", library_items, src)
            if hidden is not None:
                status[f"{src} library"] = today.isoformat()
            # Without the unlisted videos the list isn't complete, and nothing may be removed.
            merge_youtube(items, src, (hidden or {}) | found, complete=full and hidden is not None)
        if full:
            new = attempt(f"{src} playlists", channel_playlists, src)
            old = {k: v for k, v in playlists.items() if v["ch"] == src}
            if new and len(new) >= 0.9 * len(old):
                playlists = {k: v for k, v in playlists.items() if v["ch"] != src} | new
                status[f"{src} playlists"] = today.isoformat()
            elif new is not None:
                problems.append(f"{src} playlists: only {len(new)} of {len(old)} came back, so the old list stays")

    episodes = attempt("podcast feed", podcast)
    if episodes:
        worked += 1
        status["podcast feed"] = today.isoformat()
        merge_podcast(items, episodes)
    pair_podcast_videos(items, pod_videos, complete=full)

    for p in problems:
        print("::warning::" + p)
    if not worked:
        sys.exit("No source could be read; nothing was changed.")
    save(items, playlists)
    status_file.write_text(json.dumps(status, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    silent = "; ".join(silent_sources(status, today))
    if silent and os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"silent={silent}\n")
    print(f"{before} items before, {len(items)} now, {len(playlists)} playlists")


if __name__ == "__main__":
    main()
