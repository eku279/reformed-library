"""Find Bible references in English and Ukrainian titles."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = json.loads((ROOT / "taxonomy" / "books.json").read_text(encoding="utf-8"))

ORDINALS = [
    (re.compile(r"\b(?:First|1st|I)\s+(?=[A-Z])"), "1 "),
    (re.compile(r"\b(?:Second|2nd|II)\s+(?=[A-Z])"), "2 "),
    (re.compile(r"\b(?:Third|3rd|III)\s+(?=[A-Z])"), "3 "),
    (re.compile(r"\b(?:Перше|1-ше|1-е)\s+(?:послання\s+)?(?:до\s+)?(?:апостола\s+)?", re.I), "1 "),
    (re.compile(r"\b(?:Друге|2-ге|2-е)\s+(?:послання\s+)?(?:до\s+)?(?:апостола\s+)?", re.I), "2 "),
    (re.compile(r"\b(?:Третє|3-тє|3-є)\s+(?:послання\s+)?(?:до\s+)?", re.I), "3 "),
    (re.compile(r"\b([123])\s+(?:послання\s+)?до\s+(?=\w)", re.I), r"\1 "),
]


def normalise(text):
    text = text.replace("’", "'").replace("ʼ", "'").replace("‘", "'").replace("`", "'").replace("\u00a0", " ").replace("\u200b", "")
    for pattern, repl in ORDINALS:
        text = pattern.sub(repl, text)
    return text


NAMES = {}
for number, (en, en_alt, uk, uk_alt) in enumerate(BOOKS, 1):
    for name in [en, uk, *en_alt.split("|"), *uk_alt.split("|")]:
        if name:
            NAMES.setdefault(normalise(name).lower(), number)

_names = "|".join(re.escape(n) for n in sorted(NAMES, key=len, reverse=True))
_REF = re.compile(
    rf"(?<![\w])({_names})\.?\s*,?\s*(?:розділ\s+|chapter\s+)?(\d{{1,3}})(?:\s*:\s*(\d{{1,3}}))?(?:\s*[-–—]\s*(\d{{1,3}})(?:\s*:\s*(\d{{1,3}}))?)?",
    re.I,
)
CHAPTERS = [50,40,27,36,34,24,21,4,31,24,22,25,29,36,10,13,10,42,150,31,12,8,66,52,5,48,12,14,3,9,1,4,7,3,3,3,2,14,4,28,16,24,21,28,16,16,13,6,6,4,4,5,3,6,4,3,1,13,5,5,3,5,1,1,1,22]


def find_refs(title):
    """Return [[book, chapter, first verse, last verse], ...]; verses are 0 for a whole chapter."""
    found = []
    text = normalise(title)
    for m in _REF.finditer(text):
        book = NAMES[m.group(1).lower()]
        chapter, verse = int(m.group(2)), int(m.group(3) or 0)
        last, crosses = int(m.group(4) or 0), bool(m.group(5))   # crosses: "John 1:24–2:3"
        if CHAPTERS[book - 1] == 1 and not verse:      # "Jude 3" is a verse
            chapter, verse = 1, chapter
        end = 0
        if verse:
            end = 999 if crosses else max(verse, last)
        if not 1 <= chapter <= CHAPTERS[book - 1]:
            continue
        chapters = [chapter]
        if not verse and last and chapter < last <= CHAPTERS[book - 1]:   # "John 5–6"
            chapters = range(chapter, min(last, chapter + 60) + 1)
        for ch in chapters:
            if [book, ch, verse, end] not in found:
                found.append([book, ch, verse, end])
        if verse and crosses and chapter < last <= CHAPTERS[book - 1]:    # "John 1:24–2:3" is also John 2:1–3
            for ch in range(chapter + 1, last + 1):
                rest = [book, ch, 1, int(m.group(5))] if ch == last else [book, ch, 0, 0]
                if rest not in found:
                    found.append(rest)
    if not found:                       # "(1 Peter)", "(1–2 Samuel)", "(John; 1–3 John)"
        for inside in re.findall(r"\(([^()]*)\)", text):
            for part in re.split(r"\s*[;,&]\s*", inside):
                m = re.fullmatch(r"([123])\s*[-–—]\s*([123])\s+(.+)", part.strip())
                names = [f"{n} {m[3]}" for n in range(int(m[1]), int(m[2]) + 1)] if m else [part.strip()]
                for name in names:
                    book = NAMES.get(name.lower())
                    if book and [book, 0, 0, 0] not in found:
                        found.append([book, 0, 0, 0])
    return found


def book_of_playlist(title):
    """Book number when a playlist is simply named after a Bible book."""
    text = normalise(title).lower()
    text = re.sub(r"^(євангеліє від|послання до|послання|до|книга)\s+", "", text).strip()
    return NAMES.get(text, 0)
