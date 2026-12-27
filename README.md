# Reformed Library · Реформатська бібліотека

A free, searchable index of everything on three channels. It belongs to [eku279.github.io](https://eku279.github.io/), a site of free Bible lessons, daily readings and practical help in Ukrainian and English ([code](https://github.com/eku279/eku279.github.io)):

| Source | Language | Items on 26 Dec 2026 |
|---|---|---|
| [Reformed Explainer](https://www.youtube.com/@reformedexplainer) (YouTube) | English | 2,717 |
| [Реформований пояснювач](https://www.youtube.com/channel/UCKXaV8ULzpeEzRIT9ZKHymg) (YouTube) | Ukrainian | 2,671 |
| [Reformed Thinking](https://open.spotify.com/show/49UYop2J7Fdy6mzrbVuedX) (podcast) | English | 4,587 |

**Open it: https://eku279.github.io/reformed-library/**

You can search by Bible passage (`John 3:16` or `Івана 3:16`), word, author or topic, or pick a Bible book from the shelf. The page works in English and Ukrainian, and it needs no account.

The videos and episodes are made with AI tools from Scripture, commentaries and Christian books. Use them with an open Bible and alongside your church.

## Українською

Це безкоштовний покажчик усіх відео й випусків подкасту. Шукай за уривком Біблії, словом, автором або темою чи вибери книгу Біблії на полиці. Якщо знайдеш помилку, [напиши нам](https://github.com/eku279/reformed-library/issues/new).

## Link straight to a list

Anything you pick on the page is kept in its address, so you can copy the address and share it:

- John 3 in Ukrainian: `https://eku279.github.io/reformed-library/#lang=uk&book=43&ch=3`
- Prayer: `https://eku279.github.io/reformed-library/#lang=en&topic=prayer`
- A search for "grief": `https://eku279.github.io/reformed-library/#lang=en&q=grief`

`book` is the number of the Bible book from 1 (Genesis) to 66 (Revelation).

## Use the data

The whole list is one file you can open in a spreadsheet: [library.csv](https://eku279.github.io/reformed-library/library.csv). The same data for programs is [library.json](https://eku279.github.io/reformed-library/library.json).

## How it works

- `scripts/update.py` finds new, renamed and removed videos and episodes. GitHub runs it every morning and evening, and on Sundays it rereads every playlist too. Unlisted videos come from one playlist per channel (`LIBRARY_PLAYLISTS` in the script). It uses only public pages and the podcast feed, with no keys or passwords. `data/status.json` shows the last day each source could be read; if one stays silent for days, the run fails so that somebody looks.
- `scripts/refs.py` finds the Bible references in English and Ukrainian titles.
- `scripts/build.py` and `scripts/pages.py` turn `data/` into the website in `site/`.
- `taxonomy/` holds the lists of Bible books, authors, topics and book series, and says which YouTube playlist belongs to which topic.

To run it on your computer (Python 3.10 or newer):

```
python scripts/pages.py
python -m http.server -d site
```

Then open http://localhost:8000. Only `scripts/update.py` needs an extra package: `pip install yt-dlp`.

## Help

See [CONTRIBUTING.md](CONTRIBUTING.md). Wrong label, broken link or missing topic? [Open an issue](https://github.com/eku279/reformed-library/issues/new), in English or Ukrainian.

## License

The code and the index are under the [MIT license](LICENSE). The videos and episodes themselves are not part of this repository. The fonts, Piazzolla and Commissioner, are under the SIL Open Font License (see `site/fonts`).
