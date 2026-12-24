// Asks GitHub for the newest stable release each time the page opens and points the three buttons at its files.
// GitHub's "latest" never returns a draft or a test version. If GitHub does not answer, the buttons keep opening its download page.
(function (root) {
  "use strict";
  const API = "https://api.github.com/repos/mrc107/labclaudio/releases/latest";
  const FILES = {arm: /^soundClaudio-app-\d+(\.\d+)+-arm64\.zip$/, intel: /^soundClaudio-app-\d+(\.\d+)+-x86_64\.zip$/, old: /^Install-labClaudio-\d+(\.\d+)+\.zip$/};
  const FROM = "https://github.com/mrc107/labclaudio/releases/download/";

  /** GitHub's answer -> {version, date, files: {arm|intel|old: {url, size}}}, or null when it is not a usable stable release. */
  function pick(r) {
    if (!r || r.draft || r.prerelease || !/^v\d+(\.\d+)+$/.test(r.tag_name) || !Array.isArray(r.assets)) return null;
    const files = {};
    for (const k of Object.keys(FILES)) {
      const a = r.assets.find(x => FILES[k].test(x.name) && String(x.browser_download_url).startsWith(FROM + r.tag_name + "/"));
      if (a) files[k] = {url: a.browser_download_url, size: Math.round(a.size / 1e6) + " MB"};
    }
    return {version: r.tag_name.slice(1), date: r.published_at, files};
  }
  if (typeof module !== "undefined" && module.exports) { module.exports = {pick}; return; }

  const $ = id => document.getElementById(id);
  fetch(API, {headers: {Accept: "application/vnd.github+json"}}).then(r => r.ok ? r.json() : null).then(pick).then(rel => {
    if (!rel) return;
    const day = new Date(rel.date);
    $("version").textContent = "Version " + rel.version + (isNaN(day) ? "" : " · " + day.toLocaleDateString("en-GB", {day: "numeric", month: "long", year: "numeric"}));
    const keys = Object.keys(FILES), found = keys.filter(k => rel.files[k]);
    found.forEach(k => { $("dl-" + k).href = rel.files[k].url; $("size-" + k).textContent = rel.files[k].size; });
    $("note").textContent = found.length === keys.length ? "The download starts at once. Then follow the steps below."
      : "A button without a size opens the download page on GitHub.";
  }).catch(() => {});
})(typeof window !== "undefined" ? window : this);
