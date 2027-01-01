"use strict";
const REPO = "https://github.com/eku279/reformed-library";
const T = {
  en: {
    name: "Reformed Library", title: "Reformed Library: videos and podcasts by Bible passage, topic and author",
    h1: "Find a video or podcast on any Bible passage or topic",
    searchLabel: "Search", ph: "John 3:16, prayer, Spurgeon", wipe: "Clear the search", sourceLabel: "Where to look",
    src: ["Reformed Explainer: videos in English", "Реформований пояснювач: videos in Ukrainian", "Reformed Thinking: podcast in English"], kind: ["Video", "Video in Ukrainian", "Podcast"], short: "Short video", zh: "In Chinese",
    tabs: { bible: "Bible books", topic: "Topics", author: "Authors", series: "Christian books" },
    ot: "Old Testament", nt: "New Testament", chapters: name => `Chapters in ${name}`, whole: "All",
    startH: "New to the faith?", start: n => `Start with ${n} videos on the gospel, prayer and the Bible`,
    count: n => `${n.toLocaleString("en")} ${n === 1 ? "result" : "results"}`, newest: "Newest first", all: n => `All ${n.toLocaleString("en")}, newest first`,
    sort: "Order", sorts: { best: "Best match", bible: "Bible order", new: "Newest", old: "Oldest" },
    read: "To read:", chap: ref => `${ref}, a short reading`, about: "everything on this chapter",
    more: n => `Show ${n} more`, clear: "Clear all", remove: "Remove", time: (h, m) => [h && `${h} h`, (m || !h) && `${m} min`].filter(Boolean).join(" "), brief: "under 3 min", open: ["Watch", "Listen"], onYt: "Also on YouTube",
    none: "Nothing matches all of these. Try fewer words, remove a filter, or tick another source above.",
    load: "Loading the library", fail: "The list didn't load. Check your connection and reload the page.", plain: "Until then, you can open the plain lists", plainAt: "browse/index.html",
    aboutH: "About this library", about1: "This library lists every video on Reformed Explainer and Реформований пояснювач and every episode of the Reformed Thinking podcast. Some of the videos are unlisted, so you will only find them here. It checks for new ones every day.",
    about2: "The videos and episodes are made with AI tools from Scripture, commentaries and Christian books. Use them with an open Bible and alongside your church.",
    linksH: "Links", links: [["Reformed Explainer on YouTube", "https://www.youtube.com/@reformedexplainer"], ["Реформований пояснювач on YouTube", "https://www.youtube.com/channel/UCKXaV8ULzpeEzRIT9ZKHymg"], ["Reformed Thinking on Spotify", "https://open.spotify.com/show/49UYop2J7Fdy6mzrbVuedX"], ["Plain lists by book, topic and author", "browse/index.html"], ["Download the whole list (spreadsheet)", "library.csv"], ["All my free pages", "https://eku279.github.io/#en"], ["Report a wrong link or label", REPO + "/issues/new"], ["Source code", REPO]],
  },
  uk: {
    name: "Реформатська бібліотека", title: "Реформатська бібліотека: відео й подкасти за уривком Біблії, темою та автором",
    h1: "Знайди відео чи подкаст на будь-який уривок Біблії чи тему",
    searchLabel: "Пошук", ph: "Івана 3:16, молитва, Сперджен", wipe: "Очистити пошук", sourceLabel: "Де шукати",
    src: ["Reformed Explainer: відео англійською", "Реформований пояснювач: відео українською", "Reformed Thinking: подкаст англійською"], kind: ["Відео англійською", "Відео", "Подкаст англійською"], short: "Коротке відео", zh: "Китайською",
    tabs: { bible: "Книги Біблії", topic: "Теми", author: "Автори", series: "Християнські книги" },
    ot: "Старий Завіт", nt: "Новий Завіт", chapters: name => `${name}: розділи`, whole: "Усі",
    startH: "Робиш перші кроки у вірі?", start: n => `Почни з ${n} відео про Євангеліє, молитву та Біблію`,
    count: n => `${n.toLocaleString("uk")} ${plural(n, "результат", "результати", "результатів")}`, all: n => `Усі ${n.toLocaleString("uk")}, спочатку нові`,
    sort: "Порядок", sorts: { best: "Найкращий збіг", bible: "Як у Біблії", new: "Спочатку нові", old: "Спочатку старі" },
    read: "Почитати:", chap: ref => `${ref}, коротке читання`, about: "усе про цей розділ",
    more: n => `Показати ще ${n}`, clear: "Очистити все", remove: "Прибрати", time: (h, m) => [h && `${h} год`, (m || !h) && `${m} хв`].filter(Boolean).join(" "), brief: "до 3 хв", open: ["Дивитися", "Слухати"], onYt: "Є також на YouTube",
    none: "За цими умовами нічого немає. Спробуй менше слів, прибери фільтр або познач ще одне джерело вгорі.",
    load: "Бібліотека завантажується", fail: "Список не завантажився. Перевір з'єднання й онови сторінку.", plain: "А поки що можна відкрити прості списки", plainAt: "browse/uk.html",
    aboutH: "Про бібліотеку", about1: "Тут зібрано всі відео каналів Reformed Explainer і «Реформований пояснювач» та всі випуски подкасту Reformed Thinking. Частина відео доступна лише за посиланням, тому на самих каналах їх не видно. Нові додаються щодня.",
    about2: "Відео й випуски створено за допомогою ШІ на основі Писання, коментарів і християнських книг. Дивись і слухай їх із відкритою Біблією та разом зі своєю церквою.",
    linksH: "Посилання", links: [["«Реформований пояснювач» на YouTube", "https://www.youtube.com/channel/UCKXaV8ULzpeEzRIT9ZKHymg"], ["Reformed Explainer на YouTube", "https://www.youtube.com/@reformedexplainer"], ["Reformed Thinking у Spotify", "https://open.spotify.com/show/49UYop2J7Fdy6mzrbVuedX"], ["Прості списки за книгами, темами й авторами", "browse/uk.html"], ["Завантажити весь список (таблиця)", "library.csv"], ["Катехизиси українською", "https://eku279.github.io/catechism/"], ["Усі безкоштовні сторінки", "https://eku279.github.io/"], ["Повідомити про помилку", REPO + "/issues/new"], ["Код проєкту", REPO]],
  },
};
function plural(n, one, few, many) {
  const a = n % 10, b = n % 100;
  return a === 1 && b !== 11 ? one : a >= 2 && a <= 4 && (b < 12 || b > 14) ? few : many;
}
const CHANNELS = ["Reformed Explainer", "Реформований пояснювач", "Reformed Thinking"];
const ICONS = { video: "M3 1.5v13l11-6.5z", podcast: "M8 1a7 7 0 0 0-7 7v4.5A2.5 2.5 0 0 0 3.500 15H5V9H3V8a5 5 0 0 1 10 0v1h-2v6h1.500a2.500 2.500 0 0 0 2.500-2.500V8a7 7 0 0 0-7-7z" };
const GROUPS = [[5, "law"], [17, "history"], [22, "poetry"], [39, "prophets"], [44, "gospels"], [57, "paul"], [65, "letters"], [66, "revelation"]];
const cloth = n => GROUPS.find(g => n <= g[0])[1];
const $ = s => document.querySelector(s);
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter(k => k != null)); return e; };

function icon(src) {
  const ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), p = document.createElementNS(ns, "path");
  s.setAttribute("viewBox", "0 0 16 16"); s.setAttribute("aria-hidden", "true"); p.setAttribute("d", ICONS[src === 2 ? "podcast" : "video"]); s.append(p);
  return s;
}
// How long it takes to watch or hear. YouTube doesn't give the length of Shorts, but they are never over 3 minutes.
function length(it) {
  const m = Math.max(1, Math.round(it.n / 60));
  return it.n ? T[lang].time(Math.floor(m / 60), m % 60) : it.k ? T[lang].brief : "";
}

let L, REF, state, lang, view = 40, hits = [];

/* ---------- text matching ---------- */
// tests/test_search.mjs runs this part, up to "address bar", with the examples in tests/refs.json.
const refPattern = names => new RegExp(`(^|[^\\p{L}\\p{N}])(${Object.keys(names).sort((a, b) => b.length - a.length).map(n => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})(?![\\p{L}])\\.?(?:\\s*(\\d{1,3})(?:\\s*[:.]\\s*(\\d{1,3}))?(?:\\s*[-–—]\\s*(\\d{1,3})(?:\\s*:\\s*(\\d{1,3}))?)?)?`, "giu");
const norm = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u0305\u0307\u0309-\u036f\u0591-\u05c7]/g, "").normalize("NFC").replace(/['’ʼ`‘ʿʾ]/g, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim();
const STOP = new Set("the a an of in on and to for is by with в у на і й та з із зі до про за що".split(" "));
function stem(w) {
  if (/[а-яіїєґ]/.test(w)) return w.length >= 7 ? w.slice(0, -2) : w.length >= 5 ? w.slice(0, -1) : w;
  return w.length > 4 ? w.replace(/(ies|es|s|y)$/, "") : w;
}
function parseQuery(q) {
  let text = q.toLowerCase().replace(/[’ʼ`‘]/g, "'").replace(/\s+/g, " ").replace(/\b(first|1st|second|2nd|third|3rd) (?=(\p{L}+))/gu, (all, n, next) => { const d = { f: 1, 1: 1, s: 2, 2: 2, t: 3, 3: 3 }[n[0]]; return L.names[`${d} ${next}`] ? d + " " : all; }).replace(/([123])-(ше|ге|тє|е|є)(?= )/, "$1").replace(/([123]) (послання )?до /, "$1 ");
  const refs = [];
  text = text.replace(REF, (all, pre, name, ch, v, to, toVerse) => {
    if (!ch && (all.trim() !== text.trim() || L.short?.includes(name))) return all;          // "john piper" is an author, "john" alone is the book; "jn" needs a number
    let c = +ch || 0, v1 = +v || 0, last = +to || 0;
    const book = L.names[name];
    if (L.chapters[book - 1] === 1 && !v1 && (c > 1 || last)) [c, v1] = [1, c];     // "Jude 19" is a verse; "Jude 1" is the whole letter
    refs.push([book, c, v1, !v1 ? 0 : toVerse ? 999 : Math.max(v1, last), !v1 && last > c ? last : c, v1 && toVerse && last > c ? [last, +toVerse] : null]);
    return pre + " ";
  });
  const words = norm(text).split(" ").filter(w => w && !STOP.has(w));
  return { refs, words };
}
function refHit(item, [b, ch, v, vEnd = v, chEnd = ch, over]) {
  // "John 3:36–4:5" goes on into the next chapter: over is [4, 5]
  let best = over ? Math.max(refHit(item, [b, over[0], 1, over[1]]), over[0] > ch + 1 ? refHit(item, [b, ch + 1, 0, 0, over[0] - 1]) : 0) : 0;
  for (const [ib, ic, v1, v2] of item.r || []) {
    if (ib !== b) continue;
    if (!ch) best = Math.max(best, 5);
    else if (ic >= ch && ic <= chEnd) best = Math.max(best, !v ? (v1 ? 5 : 6) : !v1 ? 3 : v <= v2 && vEnd >= v1 ? 9 - Math.min(4, (Math.abs(v1 - v) + Math.abs(v2 - vEnd)) / 8) : 0);
  }
  return best;
}
function score(item, pq) {
  let s = 0;
  for (const r of pq.refs) { const h = refHit(item, r); if (!h) return 0; s += h * 10; }
  for (const w of pq.words) {
    const st = stem(w);
    if (item._t.includes(" " + w + " ")) s += 12;
    else if (item._t.includes(" " + st)) s += 8;
    else if (item._m.includes(" " + st)) s += 5;
    else return 0;
  }
  if (pq.words.length > 1 && item._t.includes(` ${pq.words.join(" ")} `)) s += 25;
  return s ? s - Math.min(4, item._t.length / 60) : 1;
}

/* ---------- address bar ---------- */
function readHash() {
  const p = new URLSearchParams(location.hash.slice(1)), num = k => Math.max(0, parseInt(p.get(k), 10) || 0);
  const idx = (list, k) => { const i = p.has(k) ? list.findIndex(x => x[0] === p.get(k)) : -1; return i < 0 ? null : i; };
  lang = T[p.get("lang")] ? p.get("lang") : lang;
  const b = num("book");
  state = { q: p.get("q") || "", book: b <= 66 ? b : 0, ch: num("ch"), topic: idx(L.topics, "topic"), author: idx(L.authorSlugs, "author"), series: idx(L.series, "series"), sort: T.en.sorts[p.get("sort")] ? p.get("sort") : "",
    src: p.has("src") ? [0, 1, 2].filter(i => p.get("src").split(",").includes(["en", "uk", "pod"][i])) : null, tab: ["topic", "author", "series"].find(k => p.has(k)) || "bible" };
}
function writeHash(push) {
  const p = new URLSearchParams();
  p.set("lang", lang);
  if (state.q) p.set("q", state.q);
  if (state.book) p.set("book", state.book);
  if (state.ch) p.set("ch", state.ch);
  if (state.topic != null) p.set("topic", L.topics[state.topic][0]);
  if (state.author != null) p.set("author", L.authorSlugs[state.author][0]);
  if (state.series != null) p.set("series", L.series[state.series][0]);
  if (state.src) p.set("src", state.src.map(i => ["en", "uk", "pod"][i]).join(","));
  if (state.sort) p.set("sort", state.sort);
  const hash = "#" + p.toString().replace(/%2C/g, ",");
  if (hash === location.hash) return;
  try { history[push ? "pushState" : "replaceState"](null, "", hash); } catch { /* too many changes in a row, or an embedded page */ }
}
const sources = () => state.src || (lang === "uk" ? [1] : [0, 2]);

/* ---------- filtering ---------- */
// A video and the podcast with the same title become one entry: a list of its versions, videos first.
function fold(items) {
  const entries = new Map();
  for (const it of items) {
    const k = it._of ?? it._i;
    if (entries.has(k)) entries.get(k).push(it); else entries.set(k, [it]);
  }
  return [...entries.values()].map(e => e.sort((a, b) => a._i - b._i));
}
const narrowed = () => state.q.trim() || state.book || state.topic != null || state.author != null || state.series != null;
function run() {
  const pq = parseQuery(state.q), on = new Set(sources()), bySrc = [0, 0, 0];
  hits = [];
  for (const it of L.items) {
    if (state.book && !refHit(it, [state.book, state.ch, 0])) continue;
    if (state.topic != null && !(it.c || []).includes(state.topic)) continue;
    if (state.author != null && !(it.a || []).includes(state.author)) continue;
    if (state.series != null && !(it.b || []).includes(state.series)) continue;
    const s = score(it, pq);
    if (!s) continue;
    bySrc[it.s]++;
    if (on.has(it.s)) hits.push([s, it]);
  }
  const mode = state.sort || (state.q.trim() ? "best" : state.book ? "bible" : "new");
  const fresh = (a, b) => (b[1].d > a[1].d) - (b[1].d < a[1].d) || a[1]._i - b[1]._i;
  const place = x => { const r = (x[1].r || []).find(r => !state.book || r[0] === state.book); return r ? r[0] * 1e6 + (r[1] || 0) * 1e3 + r[2] : 1e9; };
  hits.sort(mode === "best" ? (a, b) => b[0] - a[0] || fresh(a, b) : mode === "bible" ? (a, b) => place(a) - place(b) || fresh(a, b) : mode === "old" ? (a, b) => -fresh(a, b) : fresh);
  hits = fold(hits.map(h => h[1]));
  return { bySrc, mode };
}

const calm = () => (matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth");
// The keyboard goes along, so that the next Tab leads into the results and not back to the list above.
const toResults = () => { $("#results").scrollIntoView({ block: "start", behavior: calm() }); $("#count").focus({ preventScroll: true }); };

/* ---------- drawing ---------- */
const li = () => (lang === "uk" ? 1 : 0);
function when(d) {
  if (!d) return "";
  if (d.length === 4) return d;
  const [y, m, day] = d.split("-").map(Number);
  const text = new Date(Date.UTC(y, m - 1, day || 1)).toLocaleDateString(lang === "uk" ? "uk" : "en-GB", { year: "numeric", month: "short", day: day ? "numeric" : undefined, timeZone: "UTC" });
  return text.replace(/\sр\.$/, "");
}
const url = it => /^https:\/\//.test(it.u || "") ? it.u : (it.s === 2 ? "https://open.spotify.com/episode/" + it.i : "https://www.youtube.com/" + (it.k ? "shorts/" : "watch?v=") + it.i);
function drawItems() {
  const t = T[lang], list = $(".items");
  list.replaceChildren(...hits.slice(0, view).map(all => {
    const it = all[0], many = all.length > 1;
    const names = (it.a || []).filter(a => ![...L.authors[a].slice(0, 2), ...L.authors[a][2].split(", ")].some(n => n && it.t.includes(n))).map(a => L.authors[a][li()]);
    const main = el("div", { className: "main" }, el("a", { className: "t", href: url(it), target: "_blank", rel: "noopener", textContent: it.t, lang: it.l || (it.s === 1 ? "uk" : "en") }));
    const extra = [it.l === "zh" && t.zh, names.join(", ")].filter(Boolean);
    const onYt = !many && it.y;
    if (extra.length || onYt) {
      const p = el("div", { className: "who" }, extra.join(". "));
      if (onYt) p.append(extra.length ? ". " : "", el("a", { href: "https://www.youtube.com/watch?v=" + it.y, target: "_blank", rel: "noopener", textContent: t.onYt }));
      main.append(p);
    }
    const kinds = all.filter((x, n) => all.findIndex(y => y.s === x.s) === n);      // one label for each channel
    if (many) main.append(el("div", { className: "versions" }, ...all.map(x => {
      const a = el("a", { className: x.s === 2 ? "podcast" : "video", href: url(x), target: "_blank", rel: "noopener" }, icon(x.s), t.open[x.s === 2 ? 1 : 0] + " ", el("b", { textContent: length(x) }));
      a.setAttribute("aria-label", `${a.textContent}: ${x.t}`);
      return a;
    })));
    return el("li", {}, el("div", { className: "meta" },
      ...kinds.map(x => el("span", { className: "kind " + (x.s === 2 ? "podcast" : "video") }, icon(x.s), x.k ? t.short : t.kind[x.s])),
      many ? null : el("b", { className: "long", textContent: length(it) }),
      el("span", { className: "from", textContent: kinds.map(x => CHANNELS[x.s]).join(" + "), lang: it.s === 1 ? "uk" : "en" }), el("span", { className: "when", textContent: when(it.d) })), main);
  }));
  const left = hits.length - view, more = $(".more");
  more.hidden = left <= 0;
  more.textContent = t.more(Math.min(40, left));
}
function facetCounts(key) {
  const on = new Set(sources()), c = {}, seen = new Set();
  for (const it of L.items) if (on.has(it.s)) for (const x of key === "r" ? new Set((it.r || []).map(r => r[0])) : it[key] || []) {
    const once = (it._of ?? it._i) + "/" + x;
    if (!seen.has(once)) { seen.add(once); c[x] = (c[x] || 0) + 1; }
  }
  return c;
}
function spines(from, to, counts, label) {
  const top = Math.sqrt(Math.max(1, ...Object.values(counts)));
  const shelf = el("div", { className: "shelf", role: "group" });
  shelf.setAttribute("aria-label", label);
  for (let n = from; n <= to; n++) {
    const c = counts[n] || 0, name = L.books[n - 1][li()];
    const b = el("button", { type: "button", className: "spine", disabled: !c && state.book !== n, title: `${name}: ${c}` }, el("b", { textContent: name }), el("i", { textContent: c || "" }));
    b.style.setProperty("--h", Math.sqrt(c) / top); b.style.setProperty("--cloth", `var(--${cloth(n)})`);
    b.setAttribute("aria-pressed", state.book === n); b.setAttribute("aria-label", `${name}, ${c}`);
    b.dataset.key = "book" + n;
    b.onclick = e => { set({ book: state.book === n ? 0 : n, ch: 0 }); $(".chapters")?.scrollIntoView({ block: "nearest", behavior: calm() }); if (!e.detail && state.book === n) $(".chapters button")?.focus({ preventScroll: true }); };   // detail 0: opened with a key
    shelf.append(b);
  }
  return shelf;
}
function drawPanel() {
  const t = T[lang], panel = $("#panel"), keep = [...panel.querySelectorAll(".shelf")].map(s => s.scrollLeft), focus = document.activeElement?.dataset?.key;
  $(".tabs").replaceChildren(...Object.entries(t.tabs).map(([k, name]) => {
    const b = el("button", { type: "button", textContent: name, onclick: () => { state.tab = k; drawPanel(); $(`[data-key=tab-${k}]`).focus(); } });
    b.setAttribute("role", "tab"); b.setAttribute("aria-selected", state.tab === k); b.setAttribute("aria-controls", "panel"); b.tabIndex = state.tab === k ? 0 : -1; b.id = b.dataset.key = "tab-" + k;
    return b;
  }));
  panel.replaceChildren(); panel.setAttribute("aria-labelledby", "tab-" + state.tab);
  if (state.tab === "bible") {
    const c = facetCounts("r"), startI = L.topics.findIndex(x => x[0] === "start"), startN = facetCounts("c")[startI];
    const start = startN ? el("div", { className: "start" }, el("p", { textContent: t.startH }), el("button", { type: "button", textContent: t.start(startN), onclick: () => { set({ topic: startI, book: 0, ch: 0, q: "" }); toResults(); } })) : null;
    panel.append(el("div", { className: "shelfrow" }, spines(1, 39, c, t.ot)), el("div", { className: "shelfrow" }, spines(40, 66, c, t.nt), start));
    if (state.book) {
      const on = new Set(sources()), chs = {};
      const seen = new Set();
      for (const it of L.items) if (on.has(it.s)) for (const ch of new Set((it.r || []).filter(r => r[0] === state.book && r[1]).map(r => r[1]))) {
        const once = (it._of ?? it._i) + "/" + ch;
        if (!seen.has(once)) { seen.add(once); chs[ch] = (chs[ch] || 0) + 1; }
      }
      const keys = Object.keys(chs).map(Number);
      if (keys.length > 1) {
        const row = el("div", { className: "chapters" }, el("span", { textContent: t.chapters(L.books[state.book - 1][li()]) }));
        for (const ch of [0, ...keys]) {
          const b = el("button", { type: "button", textContent: ch || t.whole, title: ch ? String(chs[ch]) : "", onclick: () => { set({ ch }); toResults(); } });
          b.setAttribute("aria-pressed", state.ch === ch); b.dataset.key = "ch" + ch; row.append(b);
        }
        panel.append(row);
      }
    }
  } else {
    const [key, rows] = { topic: ["c", L.topics.map(x => x.slice(1))], author: ["a", L.authors], series: ["b", L.series.map(x => x.slice(1))] }[state.tab];
    const c = facetCounts(key), tab = state.tab;
    let order = rows.map((_, i) => i).filter(i => c[i] || state[tab] === i);
    if (tab !== "topic") order.sort((a, b) => (c[b] || 0) - (c[a] || 0));
    panel.append(el("ul", { className: "list" }, ...order.map(i => {
      const who = tab === "series" && rows[i][2] >= 0 ? el("small", { textContent: L.authors[rows[i][2]][li()] }) : null;
      const b = el("button", { type: "button", onclick: () => { const off = state[tab] === i; set({ [tab]: off ? null : i }); if (!off) toResults(); } }, el("span", {}, rows[i][li()], who), el("span", { className: "n", textContent: c[i] || 0 }));
      b.setAttribute("aria-pressed", state[tab] === i); b.dataset.key = tab + i;
      return el("li", {}, b);
    })));
  }
  panel.querySelectorAll(".shelf").forEach((s, i) => { s.scrollLeft = keep[i] || 0; });
  if (focus && !focus.startsWith("tab-")) panel.querySelector(`[data-key="${focus}"]`)?.focus({ preventScroll: true });
}
function drawChosen() {
  const t = T[lang], chips = [];
  const chip = (text, change) => { const b = el("button", { type: "button", textContent: text + "  ×", onclick: () => { set(change); ($(".chosen button") || $("#count")).focus({ preventScroll: true }); } }); b.setAttribute("aria-label", `${t.remove}: ${text}`); chips.push(b); };
  if (state.book) chip(L.books[state.book - 1][li()] + (state.ch ? " " + state.ch : ""), { book: 0, ch: 0 });
  if (state.topic != null) chip(L.topics[state.topic][1 + li()], { topic: null });
  if (state.author != null) chip(L.authors[state.author][li()], { author: null });
  if (state.series != null) chip(L.series[state.series][1 + li()], { series: null });
  if (chips.length + !!state.q.trim() > 1) chips.push(el("button", { type: "button", className: "all", textContent: t.clear, onclick: () => set({ q: "", book: 0, ch: 0, topic: null, author: null, series: null }) || $("#count").focus({ preventScroll: true }) }));
  $(".chosen").replaceChildren(...chips);
  $(".chosen").hidden = !chips.length;
}
// Pages on eku279.github.io about the chosen chapter or topic (topics: taxonomy/site_pages.json).
function drawRead() {
  const t = T[lang], typed = state.book ? [] : parseQuery(state.q).refs, links = [];
  const [book, ch] = state.book ? [state.book, state.ch] : typed.length === 1 ? typed[0] : [0, 0];
  if (book) {
    const names = L.books[book - 1], at = names[0].toLowerCase().replace(/ /g, "-") + "-" + (ch || 1), ref = `${names[li()].replace("Psalms", "Psalm").replace("Псалми", "Псалом")} ${ch || 1}`;
    if (ch <= L.chapters[book - 1]) links.push([`/chapters/${at}/${lang === "uk" ? "" : "en/"}`, t.chap(ref)], [`/bible/#${at}`, t.about]);
  }
  if (state.topic != null) for (const p of L.pages[L.topics[state.topic][0]] || []) links.push([p[li()], p[2 + li()]]);
  $(".read").replaceChildren(...(links.length ? [el("span", { textContent: t.read })] : []), ...links.map(([href, textContent]) => el("a", { href, textContent })));
  $(".read").hidden = !links.length;
}
function drawText() {
  const t = T[lang];
  document.documentElement.lang = lang; document.title = t.title;
  document.querySelectorAll("[data-t]").forEach(e => { e.textContent = t[e.dataset.t]; });
  if ($("#give")) $("#give").hidden = lang !== "en"; // the giving line is for English readers only
  document.querySelectorAll(".lang button").forEach(b => b.setAttribute("aria-pressed", b.dataset.lang === lang));
  $("#q").placeholder = t.ph; $(".wipe").setAttribute("aria-label", t.wipe);
  $(".name").href = "#lang=" + lang;
  $("#links").replaceChildren(...t.links.map(([text, href]) => el("li", {}, el("a", { href, textContent: text }))));
}
function draw(panel = true, push = false) {
  const t = T[lang], { bySrc, mode } = run(), on = sources();
  if (panel) drawPanel();
  if ($("#q").value !== state.q) $("#q").value = state.q;
  $(".wipe").hidden = !state.q;
  const fs = $(".sources"), had = document.activeElement?.dataset?.src;
  fs.querySelectorAll("label").forEach(x => x.remove());
  for (const i of lang === "uk" ? [1, 0, 2] : [0, 2, 1]) {
    const box = el("input", { type: "checkbox", checked: on.includes(i), onchange: e => set({ src: [0, 1, 2].filter(k => (k === i ? e.target.checked : on.includes(k))) }) });
    box.dataset.src = i;
    const mark = icon(i); mark.setAttribute("class", i === 2 ? "podcast" : "video");
    fs.append(el("label", {}, box, mark, el("span", {}, t.src[i], " ", el("span", { className: "n", textContent: bySrc[i].toLocaleString(lang) }))));
  }
  if (had != null) fs.querySelector(`[data-src="${had}"]`)?.focus();
  $("#count").textContent = narrowed() || !hits.length ? t.count(hits.length) : t.all(hits.length);
  $("#sort").replaceChildren(...Object.entries(t.sorts).filter(([k]) => k !== "best" || state.q.trim()).map(([k, name]) => el("option", { value: k, textContent: name, selected: k === mode })));
  $(".none").hidden = !!hits.length; $(".none").textContent = t.none;
  drawChosen(); drawRead(); drawItems(); writeHash(push);
}
// Back undoes one click, or a whole search, not each letter typed.
function set(change, panel = true, push = true) { Object.assign(state, change); if (!("sort" in change)) state.sort = ""; view = 40; draw(panel, push); }

/* ---------- start ---------- */
function start(data) {
  L = data;
  L.authorSlugs = L.authors.map(a => [norm(a[0]).replace(/ /g, "-")]);
  REF = refPattern(L.names);
  L.items.forEach((it, i) => { for (const n of it.w || []) L.items[n]._of = i; });
  L.items.forEach((it, i) => {
    it._i = i; it._t = ` ${norm(it.t + " " + (it.x || ""))} `;
    it._m = ` ${norm([...(it.a || []).flatMap(a => L.authors[a]), ...(it.c || []).flatMap(c => L.topics[c].slice(1)), ...(it.b || []).flatMap(b => L.series[b].slice(1, 3)), ...(it.r || []).flatMap(r => L.books[r[0] - 1])].join(" "))} `;
  });
  readHash();
  if ($("#q").value) state.q = $("#q").value;        // typed while the list was still loading
  $(".meanwhile")?.remove();
  drawText(); draw();
  if (asked || narrowed() && !scrollY) toResults();        // a link to a chapter or topic opens at its list, not above the shelves
  $(".tabs").addEventListener("keydown", e => {
    const all = Object.keys(T.en.tabs), now = all.indexOf(state.tab), to = { ArrowRight: now + 1, ArrowLeft: now + all.length - 1, Home: 0, End: all.length - 1 }[e.key];
    if (to === undefined) return;
    e.preventDefault(); state.tab = all[to % all.length]; drawPanel(); $("#tab-" + state.tab).focus();
  });
  let timer;
  $("#q").addEventListener("input", e => { clearTimeout(timer); timer = setTimeout(() => set({ q: e.target.value }, false, !state.q), 120); });
  submit = () => { clearTimeout(timer); set({ q: $("#q").value }, false, false); toResults(); };
  $(".wipe").onclick = () => { set({ q: "" }, false); $("#q").focus(); };
  $("#sort").onchange = e => set({ sort: e.target.value }, false);
  $(".more").onclick = () => { const from = view; view += 40; drawItems(); $(".items").children[from]?.querySelector("a").focus({ preventScroll: true }); };
  addEventListener("hashchange", () => { readHash(); view = 40; drawText(); draw(); });
}
// These work before the list has arrived: a search that somebody sends then waits for it.
let asked = false, submit = () => { asked = true; $("#q").blur(); };
$(".search").addEventListener("submit", e => { e.preventDefault(); submit(); });
document.querySelectorAll(".lang button").forEach(b => { b.onclick = () => { lang = b.dataset.lang; try { localStorage.setItem("lang", lang); } catch {} drawText(); L ? draw() : meanwhile(T[lang].load); }; });
// While the list is on its way, or if it doesn't come: say so, and offer the plain lists.
function meanwhile(text) {
  $("#count").textContent = text; $(".meanwhile")?.remove();
  $(".bar").after(el("p", { className: "meanwhile" }, el("a", { href: T[lang].plainAt, textContent: T[lang].plain })));
}
lang = "en";
try { const s = localStorage.getItem("site-lang"); lang = (s && (s === "uk" ? "uk" : "en")) || localStorage.getItem("lang") || (/^(uk|ru)/.test(navigator.language) ? "uk" : "en"); } catch {}
if (!T[lang]) lang = "en";
const wanted = new URLSearchParams(location.hash.slice(1)).get("lang");
if (T[wanted]) lang = wanted;
drawText();
meanwhile(T[lang].load);
if (window.LIBRARY) start(window.LIBRARY);
else fetch("library.json").then(r => { if (!r.ok) throw r.status; return r.json(); }).then(start).catch(e => { console.error(e); if (!L) meanwhile(T[lang].fail); });
