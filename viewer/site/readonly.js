// The shared, read-only pages (Collection, Shelves, New releases): loaded before labClaudio's own page script (see viewer/page.py).
// It answers the page's requests from the published copies (data/collection.json, data/news.json) and refuses everything else, so nothing can be changed.
(function (root) {
  "use strict";
  const BC = id => `https://bandcamp.com/EmbeddedPlayer/album=${id}/size=large/bgcol=ffffff/linkcol=d9482b/artwork=none/tracklist=true/transparent=true/`;

  const coverOf = r => r.cover ? "/covers/" + r.id + ".jpg" : "";

  /** The published copy -> the shape of labClaudio's GET /shelves/data. Crates list their records in shelf order. */
  function shelvesData(d) {
    if (!d || d.version !== 1 || !Array.isArray(d.records) || !Array.isArray(d.cubes)) throw new Error("the collection file is not readable");
    const releases = {}, ids = new Map(d.cubes.map(c => [c.code, []])), count = new Map();
    for (const r of d.records.slice().sort((a, b) => a.place - b.place)) {
      releases[r.id] = {id: r.id, cube: r.cube, artist: r.artist, release: r.title, label: r.label, catno: r.catno, year: r.year, country: r.country,
        styles: r.styles.join("; "), genres: r.genres.join("; "), section: r.section, added: r.added, order: r.cube ? r.place : 1e9, cover: coverOf(r), rpm: r.rpm || "",
        tracks: r.tracks.map(t => ({pos: t.pos, track: t.title, artist: t.artist, bpm: t.bpm == null ? "" : String(t.bpm), source: ""}))};
      if (!r.cube) continue;                                          // no crate yet: in List and on the Tempo map, in no crate
      if (ids.has(r.cube)) ids.get(r.cube).push(r.id);
      const k = r.cube + "\n" + r.section; count.set(k, (count.get(k) || 0) + 1);
    }
    return {needs_setup: false, releases, cubes: d.cubes.map(c => ({code: c.code, unit: c.unit, col: c.col, row: c.row, ids: ids.get(c.code),
      sections: c.sections.map(name => ({name, count: count.get(c.code + "\n" + name) || 0}))}))};
  }
  function clips(d, id) {
    const r = d.records.find(x => x.id === id) || {bandcamp: "", videos: []};
    return {bandcamp: /^[0-9]+$/.test(r.bandcamp) ? BC(r.bandcamp) : "", ...(r.bc_tracks && r.bc_tracks.length ? {bc_tracks: r.bc_tracks} : {}), videos: r.videos.filter(v => /^[A-Za-z0-9_-]{11}$/.test(v.id))};
  }
  /** The published copy -> the shape of labClaudio's GET /api/collection/all. The file lists the records in shelf order. */
  function collectionData(d) {
    shelvesData(d);                                                   // the same check that the file is readable
    const items = d.records.map((r, i) => {
      const b = r.tracks.map(t => t.bpm).filter(x => x != null), n = b.length;
      return {id: r.id, added: r.added, artist: r.artist, title: r.title, label: r.label, catno: r.catno, year: r.year, shelf: r.cube, order: r.cube ? i : 1e9,
        cover: coverOf(r), rpm: r.rpm || "", lo: n ? Math.min(...b) : null, hi: n ? Math.max(...b) : null, cube: r.cube, recorded: r.tracks.length > 0, tracks: r.tracks.length, with_bpm: n, best: n > 0 && n === r.tracks.length, worst: null, store: "none"};
    });
    return {state: "ready", error: "", total: items.length, items, fetched_at: Date.parse(d.generated + "T00:00:00") / 1000};
  }
  /** The published news -> the shape of the tracker's api_list. Every card is "open": what Marco ordered, skipped or wished for is not in the file. */
  function newsList(d) {
    if (!d || d.version !== 1 || !Array.isArray(d.cards)) throw new Error("the news file is not readable");
    return {setup: false, sendOrders: false, mail: true, cards: d.cards.map(c => ({id: c.id, status: "open", url: c.url, host: c.host, kind: c.kind, title: c.title,
      context: "", catno: c.catno, genres: c.genres, personal: c.tip, priority: c.first, image: c.image, deejay_url: c.deejay_url, received: c.received,
      subject: "", msg_id: "", hasDeejay: !!c.deejay_url, notes: "", webOrder: "", shop: "", orderVia: "mail", price: c.price, currency: c.currency, price_src: ""}))};
  }
  /** The tracker's gs(): two questions are answered, everything else is refused. */
  function makeGs(realFetch) {
    let file;
    const data = () => file || (file = realFetch("/data/news.json", {credentials: "same-origin"}).then(r => {
      if (!r.ok) throw new Error("reload the page, you may need to sign in again");
      return r.json();
    }).catch(e => { file = null; throw e; }));
    return async function (fn, id) {
      if (fn === "api_list") return newsList(await data());
      if (fn === "api_sources") return structuredClone(((await data()).cards.find(c => c.id === id) || {sources: []}).sources);
      throw new Error("This is a read-only copy.");
    };
  }
  /** A fetch() that knows a few addresses. Anything else, and anything that is not a plain read, is refused without leaving the page. */
  function makeFetch(realFetch) {
    let file;
    const data = () => file || (file = realFetch("/data/collection.json", {credentials: "same-origin"}).then(r => {
      if (!r.ok) throw new Error("reload the page, you may need to sign in again");
      return r.json();
    }).catch(e => { file = null; throw e; }));
    const answer = (obj, status) => ({ok: status === 200, status, json: async () => obj});
    return async function (address, options) {
      const u = new URL(String(address), "http://page.invalid/");
      if (options && options.method && options.method !== "GET") return answer({error: "This is a read-only copy."}, 405);
      if (u.pathname === "/shelves/data") return answer(shelvesData(await data()), 200);
      if (u.pathname === "/shelves/clips") return answer(clips(await data(), u.searchParams.get("id")), 200);
      if (u.pathname === "/pairings") return answer({pairs: []}, 200);          // good pairings stay on the owner's Mac
      if (u.pathname === "/api/collection/all") return answer(collectionData(await data()), 200);
      if (u.pathname === "/api/collection") { const c = collectionData(await data()); return answer({page: 1, pages: 1, total: c.total, items: c.items}, 200); }
      return answer({error: "Not part of the shared copy."}, 404);
    };
  }

  if (typeof module !== "undefined" && module.exports) { module.exports = {shelvesData, clips, makeFetch, collectionData, newsList, makeGs}; return; }

  const realFetch = root.fetch.bind(root);
  root.fetch = makeFetch(realFetch);
  root.gs = makeGs(realFetch);
  realFetch("/data/switches.json", {credentials: "same-origin"}).then(r => r.json())                // show only the tabs this person can open
    .then(l => l.forEach(k => /^[a-z]+$/.test(k) && document.documentElement.classList.add("may-" + k))).catch(() => {});
  const same = x => x, none = () => "";                               // the page's hooks for parts that are not shared
  root.DGUI = {cell: none, filterReleases: same, filterTracks: same, sortRel: none, sortTrack: none, active: () => false, clearChips: none,
    activeChips: () => [], panel: none, statusLine: none, bulk: none, leaveOutExcluded: same};
  root.ShelfBandcamp = {attach: none};
  root.TrackerFirstRun = {goToSettings: () => false, seenSettings: () => true, show: none};
  root.TrackerSetup = {isNoMail: () => false, show: none};
  root.TrackerBackfillView = {mount: none};
  root.TrackerSyncView = {describe: () => ({text: "", phase: "", cards: [], token: null, canApply: false})};
})(typeof window !== "undefined" ? window : this);
