// The shared, read-only Shelves page: loaded before labClaudio's own page script (see viewer/page.py).
// It answers the page's requests from the published copy (data/collection.json) and refuses everything else, so nothing can be changed.
(function (root) {
  "use strict";
  const BC = id => `https://bandcamp.com/EmbeddedPlayer/album=${id}/size=large/bgcol=ffffff/linkcol=d9482b/artwork=none/tracklist=true/transparent=true/`;

  /** The published copy -> the shape of labClaudio's GET /shelves/data. Crates list their records in shelf order. */
  function shelvesData(d) {
    if (!d || d.version !== 1 || !Array.isArray(d.records) || !Array.isArray(d.cubes)) throw new Error("the collection file is not readable");
    const releases = {}, ids = new Map(d.cubes.map(c => [c.code, []])), count = new Map();
    for (const r of d.records.slice().sort((a, b) => a.place - b.place)) {
      releases[r.id] = {id: r.id, cube: r.cube, artist: r.artist, release: r.title, label: r.label, catno: r.catno, year: r.year, country: r.country,
        styles: r.styles.join("; "), genres: r.genres.join("; "), section: r.section, added: r.added, order: r.place, cover: r.cover,
        tracks: r.tracks.map(t => ({pos: t.pos, track: t.title, artist: t.artist, bpm: t.bpm == null ? "" : String(t.bpm), source: ""}))};
      if (ids.has(r.cube)) ids.get(r.cube).push(r.id);
      const k = r.cube + "\n" + r.section; count.set(k, (count.get(k) || 0) + 1);
    }
    return {needs_setup: false, releases, cubes: d.cubes.map(c => ({code: c.code, unit: c.unit, col: c.col, row: c.row, ids: ids.get(c.code),
      sections: c.sections.map(name => ({name, count: count.get(c.code + "\n" + name) || 0}))}))};
  }
  function clips(d, id) {
    const r = d.records.find(x => x.id === id) || {bandcamp: "", videos: []};
    return {bandcamp: /^[0-9]+$/.test(r.bandcamp) ? BC(r.bandcamp) : "", videos: r.videos.filter(v => /^[A-Za-z0-9_-]{11}$/.test(v.id))};
  }
  /** A fetch() that knows three addresses. Anything else, and anything that is not a plain read, is refused without leaving the page. */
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
      return answer({error: "Not part of the shared copy."}, 404);
    };
  }

  if (typeof module !== "undefined" && module.exports) { module.exports = {shelvesData, clips, makeFetch}; return; }

  root.fetch = makeFetch(root.fetch.bind(root));
  const same = x => x, none = () => "";                               // the page's hooks for parts that are not shared
  root.DGUI = {cell: none, filterReleases: same, filterTracks: same, sortRel: none, sortTrack: none, active: () => false, clearChips: none,
    activeChips: () => [], panel: none, statusLine: none, bulk: none, leaveOutExcluded: same};
  root.ShelfBandcamp = {attach: none};
})(typeof window !== "undefined" ? window : this);
