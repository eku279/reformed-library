"""Write plain list pages (site/browse/) that work without JavaScript and that search engines can read."""
import html
import re

import build

SITE = build.SITE
URL = "https://eku279.github.io/reformed-library/"
WORDS = {
    "en": dict(name="Reformed Library", h1="Browse the library", desc="Reformed videos and podcast episodes by Bible book, topic, author and book, free.",
               book="Bible books", topic="Topics", author="Authors", series="Christian books", all="All lists",
               search="Search this list", other="Українською", kinds={0: "Videos: Reformed Explainer", 2: "Podcast: Reformed Thinking"}, on="on", zh="In Chinese",
               read="To read:", book_read="{}, chapter by chapter"),
    "uk": dict(name="Реформатська бібліотека", h1="Уся бібліотека списками", desc="Реформатські відео за книгою Біблії, темою, автором і книгою, безкоштовно.",
               book="Книги Біблії", topic="Теми", author="Автори", series="Християнські книги", all="Усі списки",
               search="Шукати в цьому списку", other="In English", kinds={1: "Відео: Реформований пояснювач"}, on="", zh="Китайською",
               read="Почитати:", book_read="{}, розділ за розділом"),
}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def page(lang, title, desc, body, path, other):
    w = WORDS[lang]
    up = "../" * path.count("/")
    alt = "".join(f'<link rel="alternate" hreflang="{k}" href="{URL}{p}">' for k, p in ((lang, path), ("uk" if lang == "en" else "en", other))) if other else ""
    share = "".join(f'<meta property="og:{k}" content="{html.escape(v)}">' for k, v in dict(type="website", url=URL + path, title=title, description=desc, locale="en_US" if lang == "en" else "uk_UA", image=URL + "share.png").items())
    share += '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
    switch = f'<a href="{up}{other}">{w["other"]}</a>' if other else ""
    (SITE / path).parent.mkdir(parents=True, exist_ok=True)
    (SITE / path).write_text(f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{URL}{path}">{alt}{share}<link rel="stylesheet" href="{up}style.css"></head>
<body class="plain"><header class="wrap"><div class="top"><a class="name" href="{up}index.html#lang={lang}">{w["name"]}</a>{switch}</div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap"></div></footer><script src="/next.js" data-page="library" defer></script></body></html>
""", encoding="utf-8")
    return path


def to_read(lib, lang, kind, ident, names):
    """Links to the pages of eku279.github.io about this Bible book or topic (topics: taxonomy/site_pages.json)."""
    li = ("en", "uk").index(lang)
    if kind == "book":
        links = [(f"/chapters/{slug(names[0])}-1/{'en/' if lang == 'en' else ''}", WORDS[lang]["book_read"].format(names[li]))]
    elif kind == "topic":
        links = [(p[li], p[2 + li]) for p in lib["pages"].get(lib["topics"][ident][0], [])]
    else:
        links = []
    return f'<p class="read"><span>{WORDS[lang]["read"]}</span>' + "".join(f'<a href="{u}">{html.escape(t)}</a>' for u, t in links) + "</p>" if links else ""


def main():
    lib = build.main()
    paths = ["index.html"]
    newest = {}     # the day of the newest item in each list, for the sitemap
    n_books = len(lib["books"])
    author_slug = [re.sub(r" +", "-", re.sub(r"[^\w]+", " ", a[0].lower().replace("é", "e").replace("'", "")).strip()) for a in lib["authors"]]
    groups = {
        "book": [(i + 1, slug(b[0]), b, f"book={i + 1}") for i, b in enumerate(lib["books"])],
        "topic": [(i, t[0], t[1:3], f"topic={t[0]}") for i, t in enumerate(lib["topics"])],
        "author": [(i, author_slug[i], a[:2], f"author={author_slug[i]}") for i, a in enumerate(lib["authors"])],
        "series": [(i, s[0], s[1:3], f"series={s[0]}") for i, s in enumerate(lib["series"])],
    }
    field = {"topic": "c", "author": "a", "series": "b"}

    def has(it, kind, ident):
        return any(r[0] == ident for r in it.get("r", [])) if kind == "book" else ident in it.get(field[kind], [])

    listed = {(lang, kind, ident): [it for it in lib["items"] if it["s"] in WORDS[lang]["kinds"] and has(it, kind, ident)]
              for lang in WORDS for kind, rows in groups.items() for ident, *_ in rows}
    for li, lang in enumerate(("en", "uk")):
        w, other = WORDS[lang], ("uk", "en")[li]
        index = f"<h1>{w['h1']}</h1>"
        for kind, rows in groups.items():
            index += f'<h2>{w[kind]}</h2><ul class="links">'
            for ident, name_slug, names, query in rows:
                items = listed[lang, kind, ident]
                if not items:
                    continue
                name, path = names[li], f"browse/{lang}/{kind}-{name_slug}.html"
                index += f'<li><a href="{lang}/{kind}-{name_slug}.html">{html.escape(name)}</a> ({len(items)})</li>'
                if kind == "book":
                    items = sorted(items, key=lambda it: min((r[1], r[2]) for r in it["r"] if r[0] == ident))
                body = f'<h1>{html.escape(name)}</h1><p><a href="../../index.html#lang={lang}&amp;{query}">{w["search"]}</a></p>' + to_read(lib, lang, kind, ident, names)
                for source, label in w["kinds"].items():
                    part = [it for it in items if it["s"] == source]
                    if part:
                        body += f'<h2>{label} ({len(part)})</h2><ol class="items">' + "".join(
                            f'<li><div class="meta"><b class="long">{length(it, lang)}</b></div>'
                            f'<div class="main"><a class="t" href="{html.escape(href(it))}"{zh(it)}>{html.escape(it["t"])}</a>{f'<div class="who">{w["zh"]}</div>' if it.get("l") == "zh" else ""}</div></li>' for it in part) + "</ol>"
                body += f'<p><a href="../{"index" if lang == "en" else "uk"}.html">{w["all"]}</a></p>'
                twin = f"browse/{other}/{kind}-{name_slug}.html" if listed[other, kind, ident] else ""
                newest[path] = max((it["d"] for it in items if len(it.get("d") or "") == 10), default="")
                paths.append(page(lang, f"{name} | {w['name']}", f"{name}. {w['desc']}", body, path, twin))
            index += "</ul>"
        paths.append(page(lang, f"{w['h1']} | {w['name']}", w["desc"], index, "browse/index.html" if lang == "en" else "browse/uk.html",
                          "browse/uk.html" if lang == "en" else "browse/index.html"))
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"<url><loc>{URL}{'' if p == 'index.html' else p}</loc>{f'<lastmod>{day}</lastmod>' if day else ''}</url>\n" for p in paths for day in [newest.get(p, lib['updated'][:10])]) + "</urlset>\n", encoding="utf-8")
    print(f"{len(paths)} pages from {n_books} Bible books and {sum(map(len, groups.values())) - n_books} other lists")


def length(it, lang):
    """How long an item takes, such as "9 min" or "1 h 21 min". Shorts come without a length, but are never over 3 minutes."""
    hour, minute = ("h", "min") if lang == "en" else ("год", "хв")
    if not it["n"]:
        return ("under 3 min" if lang == "en" else "до 3 хв") if it.get("k") else ""
    h, m = divmod(max(1, round(it["n"] / 60)), 60)
    return " ".join(([f"{h} {hour}"] if h else []) + ([f"{m} {minute}"] if m or not h else []))


def zh(it):
    return ' lang="zh"' if it.get("l") == "zh" else ""


def href(it):
    return build.link({"url": it.get("u"), "src": build.SOURCES[it["s"]], "id": it["i"], "short": it.get("k")})


if __name__ == "__main__":
    main()
