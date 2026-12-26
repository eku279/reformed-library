"""Look for new, renamed and removed videos and episodes, and update data/.

    python scripts/update.py           # daily: newest items only
    python scripts/update.py --full    # weekly: every video, episode and playlist

No account or API key is needed. It reads the public YouTube feeds, the public podcast
feed, and (through yt-dlp) the public channel pages.
"""
import argparse
import json
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime

from refs import ROOT

DATA = ROOT / "data"
CHANNELS = {
    "en": ("UC3roilJTBSLPqlpRUzZQ8Fw", "en"),
    "uk": ("UCKXaV8ULzpeEzRIT9ZKHymg", "uk"),
    "pod": ("UCRIqUD2NaixTu1o5Fbhdorg", "en"),   # Reformed Thinking on YouTube: same episodes as the podcast
}
PODCAST_FEED = "https://anchor.fm/s/e2555be4/podcast/rss"
HIDDEN_PLAYLISTS = {"To Be Watched"}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"

problems = []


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


def seconds(text):
    total = 0
    for part in (text or "0").split(":"):
        total = total * 60 + int(float(part or 0))
    return total


# ---------- sources ----------
def youtube_feed(channel):
    root = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={channel}"))
    out = {}
    for e in root.findall("a:entry", NS):
        link = e.find("a:link", NS).get("href")
        out[e.find("yt:videoId", NS).text] = {
            "t": e.find("a:title", NS).text.strip(), "date": e.find("a:published", NS).text[:10], "short": "/shorts/" in link}
    if not out:
        raise ValueError("empty feed")
    return out


def listing(url, lang="en", limit=None):
    import yt_dlp

    opts = {"extract_flat": "in_playlist", "quiet": True, "no_warnings": True, "skip_download": True,
            "extractor_args": {"youtube": {"lang": [lang]}, "youtubetab": {"approximate_date": [""]}}}
    if limit:
        opts["playlistend"] = limit
    with yt_dlp.YoutubeDL(opts) as ydl:
        return [e for e in ydl.extract_info(url, download=False)["entries"] if e and e.get("id")]


def channel_items(src, limit):
    """Every public video (or the newest `limit`), with Shorts marked."""
    channel, lang = CHANNELS[src]
    out = {}
    for tab, short in (("UULF", False), ("UUSH", True)):
        url = f"https://www.youtube.com/playlist?list={tab}{channel[2:]}"
        try:
            entries = listing(url, "en", limit)
        except Exception:
            if short:        # a channel without Shorts has no Shorts list
                continue
            raise
        titles = {e["id"]: e["title"] for e in listing(url, lang, limit)} if lang != "en" else {}
        for e in entries:
            stamp = e.get("timestamp")
            row = {"t": (titles.get(e["id"]) or e["title"] or "").strip(), "sec": int(e.get("duration") or 0), "short": short}
            if stamp:
                row["approx"] = rough_date(datetime.fromtimestamp(stamp, timezone.utc).date())
            if titles and e["title"] and e["title"] != row["t"]:
                row["en"] = e["title"].strip()
            if row["t"] and row["t"] not in ("[Private video]", "[Deleted video]"):
                out[e["id"]] = row
    return out


def rough_date(d):
    """YouTube only says "3 weeks ago", so keep no more detail than that."""
    days = (date.today() - d).days
    return d.isoformat() if days < 14 else d.isoformat()[:7] if days < 360 else d.isoformat()[:4]


def podcast():
    out = []
    for item in ET.fromstring(get(PODCAST_FEED)).iter("item"):
        out.append({"guid": item.findtext("guid", "").strip(), "t": (item.findtext("title") or "").strip(),
                    "date": parsedate_to_datetime(item.findtext("pubDate")).date().isoformat(),
                    "sec": seconds(item.findtext(f"{ITUNES}duration")), "url": (item.findtext("link") or "").strip()})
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
            it = {"id": vid, "src": src, "t": new["t"], "date": new.get("date") or new.get("approx", ""), "sec": new.get("sec", 0)}
            items.append(it)
            print(f"+ {src}: {new['t']}")
        it["t"] = new["t"]
        if new.get("date"):                       # exact date from the feed
            it["date"] = new["date"]
        elif not it.get("date"):
            it["date"] = new.get("approx", "")
        if new.get("sec"):
            it["sec"] = new["sec"]
        if new.get("short"):
            it["short"] = 1
        if new.get("en"):
            it["en"] = new["en"]
    if complete and len(found) >= 0.97 * len(known):
        gone = [v for v in known if v not in found]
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
            it = {"id": ep["guid"], "src": "pod", "t": ep["t"], "date": ep["date"], "sec": ep["sec"], "url": ep["url"], "guid": ep["guid"]}
            items.append(it)
            print(f"+ podcast: {ep['t']}")
        it["t"], it["sec"] = ep["t"], ep["sec"] or it["sec"]
        seen.add(id(it))
    if len(episodes) >= 0.97 * len(known):
        for i in known:
            if id(i) not in seen:
                print(f"- podcast: {i['t']}")
        items[:] = [i for i in items if i["src"] != "pod" or id(i) in seen]


def pair_podcast_videos(items, videos):
    """Give each episode the YouTube copy with the same title."""
    taken = {i["yt"] for i in items if i.get("yt")}
    free = defaultdict(list)
    for vid, v in videos.items():
        if vid not in taken:
            free[key(v["t"])].append(vid)
    for i in items:
        if i["src"] == "pod" and not i.get("yt") and free[key(i["t"])]:
            i["yt"] = free[key(i["t"])].pop(0)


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
    before = len(items)
    worked = 0

    for src, (channel, _) in CHANNELS.items():
        feed = attempt(f"{src} feed", youtube_feed, channel)
        pages = attempt(f"{src} channel page", channel_items, src, None if full else 60)
        found = dict(pages or {})
        for vid, f in (feed or {}).items():
            # The feed always has the original title; the channel page may show a translated one.
            found[vid] = {**found.get(vid, {}), **f}
        worked += bool(found)
        if src == "pod":
            pair_podcast_videos(items, found)
        elif found:
            merge_youtube(items, src, found, complete=full and bool(pages))
        if full and pages:
            new = attempt(f"{src} playlists", channel_playlists, src)
            old = {k: v for k, v in playlists.items() if v["ch"] == src}
            if new and len(new) >= 0.9 * len(old):
                playlists = {k: v for k, v in playlists.items() if v["ch"] != src} | new

    episodes = attempt("podcast feed", podcast)
    if episodes:
        worked += 1
        merge_podcast(items, episodes)

    for p in problems:
        print("::warning::" + p)
    if not worked:
        sys.exit("No source could be read; nothing was changed.")
    save(items, playlists)
    print(f"{before} items before, {len(items)} now, {len(playlists)} playlists")


if __name__ == "__main__":
    main()
