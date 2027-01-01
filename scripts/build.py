"""Turn data/items.json + data/playlists.json into the files the website reads.

    python scripts/build.py

Writes site/library.json (compact, for the page) and site/library.csv (for anyone who
wants the list in a spreadsheet).
"""
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from refs import BOOKS, NAMES, ROOT, book_of_playlist, find_refs

DATA, TAX, SITE = ROOT / "data", ROOT / "taxonomy", ROOT / "site"
SOURCES = ["en", "uk", "pod"]
# How many chapters each Bible book has: the site links a chapter to its reading on eku279.github.io/chapters/.
CHAPTERS = [50, 40, 27, 36, 34, 24, 21, 4, 31, 24, 22, 25, 29, 36, 10, 13, 10, 42, 150, 31, 12, 8, 66, 52, 5, 48, 12, 14, 3, 9, 1, 4, 7, 3, 3, 3, 2, 14, 4, 28, 16, 24, 21, 28, 16, 16, 13, 6, 6, 4, 4, 5, 3, 6, 4, 3, 1, 13, 5, 5, 3, 5, 1, 1, 1, 22]

# Topics a title gives away even before the video is added to a playlist.
TITLE_TOPICS = [
    ("greek", re.compile(r"^\W*[\u0370-\u03ff\u1f00-\u1fff]{2,}")),
    ("hebrew", re.compile(r"^\W*[\u0590-\u05ff]{2,}")),
    ("grammar", re.compile(r"in the English Bible|в англійській Біблії", re.I)),
    ("ukraine", re.compile(r"\bUkrain|\bУкраїн", re.I)),
]


def title_rules():
    """Words in a title that put an item under a topic (taxonomy/title_topics.json)."""
    rules = [(topic, {s: re.compile(r["uk" if s == "uk" else "en"], re.I) for s in SOURCES}, re.compile(r["not"], re.I) if r.get("not") else None)
             for topic, r in load(TAX / "title_topics.json").items()]
    return lambda title, src: [t for t, words, wrong in rules if words[src].search(title) and not (wrong and wrong.search(title))]


def same_title(items):
    """Items that belong in one entry: {position of the first: positions of the others}.

    An English video goes with the podcast episode of the same title, and a video that was
    uploaded twice goes with its newer copy. Shorts stay on their own.
    """
    groups = defaultdict(list)
    for n, it in enumerate(items):        # videos come before episodes, newest first
        if not it.get("short"):
            groups["uk" if it["src"] == "uk" else "en", re.sub(r"\W+", "", it["t"].lower())].append(n)
    return {g[0]: g[1:] for g in groups.values() if len(g) > 1}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def squash(text):
    return re.sub(r"[^\w]+", " ", text.replace("ʼ", "'")).strip().lower()


def author_part(title):
    """The bit of a title that names the author: after "|", or after a last dash or "by"."""
    if "|" in title:
        return title.rsplit("|", 1)[1]
    m = re.search(r"(?:\s[—–]\s|\sby\s|автор\s+[—–-]\s+)([^—–|()]{4,45})$", title)
    return m[1] if m else ""


def main():
    items = load(DATA / "items.json")
    playlists = load(DATA / "playlists.json")
    authors, topics, series = (load(TAX / f"{n}.json") for n in ("authors", "topics", "series"))

    a_match = [(i, re.compile(a["en_match"], re.I), re.compile(a["uk_match"], re.I)) for i, a in enumerate(authors)]

    def find_authors(text):
        return [i for i, en, uk in a_match if text and (en.search(text) or uk.search(text))]

    a_index = {a["id"]: i for i, a in enumerate(authors)}
    t_index = {t["id"]: i for i, t in enumerate(topics)}
    pl_topics, pl_series = defaultdict(list), {}
    for i, t in enumerate(topics):
        for name in t["playlists"]:
            pl_topics[squash(name)].append(i)
    for i, s in enumerate(series):
        for name in s["playlists"]:
            pl_series[squash(name)] = i
    plain_names = {squash(n): a_index[a["id"]] for a in authors for n in (a["en"], a["uk"])}
    plain_names |= {"saint augustine": a_index["augustine"], "augustine of hippo": a_index["augustine"],
                    "святий августин": a_index["augustine"], "іоанн золотоуст": a_index["chrysostom"]}

    by_hand = load(TAX / "videos.json")     # labels for single videos whose title doesn't say enough
    unsorted = {squash(n) for n in load(TAX / "unsorted.json")}
    tags = defaultdict(lambda: (set(), set(), set(), set()))     # books, authors, topics, series
    unknown = Counter()
    for pl in playlists.values():
        name = squash(pl["title"])
        book = book_of_playlist(pl["title"])
        who = []
        if name in plain_names:
            who = [plain_names[name]]
        elif name in pl_series:
            w = series[pl_series[name]]["author"]
            who = [a_index[w]] if w else []
        else:
            who = find_authors(pl["title"].rsplit(" by ", 1)[1] if " by " in pl["title"] else author_part(pl["title"]) or pl["title"])
        if name not in unsorted and not (book or who or name in pl_topics or name in pl_series):
            unknown[pl["title"]] += 1
        for vid in pl["videos"]:
            b, a, t, s = tags[vid]
            if book:
                b.add(book)
            a.update(who)
            t.update(pl_topics.get(name, []))
            if name in pl_series:
                s.add(pl_series[name])

    out, rows, by_title, together = [], [], title_rules(), same_title(items)
    chosen, silent = [], []
    for n, it in enumerate(items):
        b, a, t, s = (set(x) for x in tags.get(it.get("yt") or it["id"], (set(),) * 4))
        refs = find_refs(it["t"]) or (find_refs(it["en"]) if it.get("en") else [])
        mine = by_hand.get(it["id"], {})
        refs += [r for r in mine.get("refs", []) if r not in refs]
        refs += [[n, 0, 0, 0] for n in sorted(b) if n not in {r[0] for r in refs}]
        a.update(find_authors(author_part(it["t"])))
        for topic, rx in TITLE_TOPICS:
            if rx.search(it["t"]):
                t.add(t_index[topic])
        t.update(t_index[topic] for topic in [*by_title(it["t"], it["src"]), *mine.get("topics", [])])
        if it["src"] == "uk" and it.get("short") and not refs:      # the Ukrainian Shorts are the «Коли болить» reels; their titles are only hooks
            t.add(t_index["grief"])
        row = {"i": it["id"], "s": SOURCES.index(it["src"]), "t": it["t"].strip(), "d": it.get("date", ""), "n": it.get("sec", 0)}
        for key, val in (("r", refs), ("a", sorted(a)), ("c", sorted(t)), ("b", sorted(s))):
            if val:
                row[key] = val
        if it.get("short"):
            row["k"] = 1
            if not {"r", "a", "c", "b"} & row.keys():
                silent.append(row["t"])
        if mine.get("lang"):
            row["l"] = mine["lang"]
        if it.get("yt"):
            row["y"] = it["yt"]
        if n in together:
            row["w"] = together[n]
        if it.get("url"):
            row["u"] = it["url"]
        if it.get("en") and it["en"] != it["t"] and not re.search("[а-яіїєґ]{3}", it["en"], re.I):
            row["x"] = it["en"].rstrip(".")
        out.append(row)
        chosen.append(t)
        rows.append([
            {"en": "English video", "uk": "Ukrainian video", "pod": "Podcast (English)", "zh": "Chinese video"}[mine.get("lang", it["src"])], row["t"], row["d"],
            round(row["n"] / 60, 1) if row["n"] else "",
            "; ".join(BOOKS[r[0] - 1][0] + (f" {r[1]}" if r[1] else "") + verses(r) for r in refs),
            "; ".join(authors[x]["en"] for x in sorted(a)), "; ".join(topics[x]["en"] for x in sorted(t)),
            "; ".join(series[x]["en"] for x in sorted(s)), link(it), f"https://www.youtube.com/watch?v={it['yt']}" if it.get("yt") else "",
        ])

    # The same talk belongs to the same topics, as a video and as a podcast.
    for first, others in together.items():
        shared = set().union(*(chosen[n] for n in (first, *others))) - {t_index["start"]}
        for n in (first, *others):
            if chosen[n] | shared:
                out[n]["c"] = sorted(chosen[n] | shared)
                rows[n][6] = "; ".join(topics[x]["en"] for x in out[n]["c"])

    # Short names such as "Jn" and "Мт" only count in the search box, and only before a number: in titles they could be ordinary words.
    short = {name.lower(): n for n, names in enumerate(load(TAX / "short_names.json").values(), 1) for name in names}

    SITE.mkdir(exist_ok=True)
    lib = {
        "updated": max(i.get("date", "")[:10] for i in items),
        "books": [[x[0], x[2]] for x in BOOKS],
        "chapters": CHAPTERS,
        "names": NAMES | short,
        "short": list(short),
        "authors": [[x["en"], x["uk"], x["also"]] for x in authors],
        "topics": [[x["id"], x["en"], x["uk"]] for x in topics],
        "pages": {t: [[p.get("url_en", p["url"]), p["url"], p["en"], p["uk"]] for p in ps] for t, ps in load(TAX / "site_pages.json").items()},
        "series": [[x["id"], x["en"], x["uk"], a_index[x["author"]] if x["author"] else -1] for x in series],
        "items": out,
    }
    (SITE / "library.json").write_text(json.dumps(lib, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    with open(SITE / "library.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Source", "Title", "Date", "Minutes", "Bible references", "Author", "Topics", "Book series", "Link", "Podcast on YouTube"])
        w.writerows(rows)

    print(f"{len(out)} items:", dict(Counter(i["src"] for i in items)))
    print("with a Bible book:", sum("r" in o for o in out), "| author:", sum("a" in o for o in out),
          "| topic:", sum("c" in o for o in out), "| none of these:", sum(not ({"r", "a", "c", "b"} & o.keys()) for o in out))
    if unknown:
        print("::notice::Playlists not sorted yet (add them in taxonomy/):", "; ".join(unknown))
    if silent:
        print("::notice::Shorts without a label yet (add them in taxonomy/videos.json):", "; ".join(silent))
    return lib


def verses(ref):
    _, _, first, last = ref
    return "" if not first else f":{first}" + (f"-{last}" if first < last < 999 else "")


def link(it):
    if it.get("url"):
        return it["url"]
    if it["src"] == "pod":
        return f"https://open.spotify.com/episode/{it['id']}"
    return f"https://www.youtube.com/{'shorts/' if it.get('short') else 'watch?v='}{it['id']}"


if __name__ == "__main__":
    main()
