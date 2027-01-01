# Helping with the library

You don't need to know how to code. The most useful help is telling us when something is wrong:

- a link that doesn't open
- a video under the wrong Bible passage, author or topic
- a topic people look for that isn't there

[Open an issue](https://github.com/eku279/reformed-library/issues/new) with the title of the video. Ukrainian or English, either is fine.

## Changing the lists yourself

The lists are plain text files in `taxonomy/`:

| File | What it holds |
|---|---|
| `books.json` | Bible book names and the short or older forms people use |
| `short_names.json` | Shorter forms, such as `Jn 3` and `Мт 5`, that only the search box reads, and only before a number |
| `authors.json` | Authors, with the spellings to look for in titles |
| `topics.json` | Topics, and the YouTube playlists that belong to each |
| `series.json` | Books explained chapter by chapter |
| `title_topics.json` | Words in a title that put a video under a topic |
| `videos.json` | Labels for single videos whose title doesn't say enough: topics, Bible passages (book number, chapter, first and last verse) and `"lang": "zh"` for Chinese |
| `unsorted.json` | Playlists too small to need a topic or series |

After a change, run `python -m unittest discover tests`, `python scripts/pages.py` and `node --test tests/test_search.mjs`. The build prints any playlist that isn't sorted yet.

Please don't edit `data/` by hand: the daily update writes it, and your change would be lost.

## Допомога українською

Найбільше допомагає, коли ти повідомляєш про помилку: посилання не відкривається, відео стоїть не під тим уривком, автором чи темою, або бракує потрібної теми. [Створи звернення](https://github.com/eku279/reformed-library/issues/new) і вкажи назву відео.
