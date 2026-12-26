// Keeps the Inbox player going while another page is shown. Only the Inbox has a player, so only the Inbox is the shell:
// the other page opens in a same-origin frame above the deck, and the inbox stays loaded underneath (inert).
// SiteShell(keep, idle): keep() = is there anything to keep playing (if not, links load pages as usual); idle() = hide the deck.
window.SiteShell = function (keep, idle) {
  'use strict';
  const PAGES = ['hub', 'arrivals', 'totals', 'settings'], title = document.title;
  const nameOf = path => path.split('/').pop().replace(/\.html$/, '');   // '' or 'index' = the inbox (the server may drop .html)
  let frame = null;

  function cover(on) {
    document.body.classList.toggle('framed', on);
    document.querySelector('.deck').classList.toggle('idle', on && idle());
    for (const el of document.body.children) if (!el.matches('.deck,.toast,.sc-frame,script')) el.inert = on;
  }
  function close() {
    if (!frame) return;
    frame.remove(); frame = null; cover(false); document.title = title;
  }
  function show(name) {
    // replace(), so that pages changing inside the frame add no history of their own: Back always returns to the inbox
    if (frame) { frame.contentWindow.location.replace(name + '.html'); return; }
    frame = document.createElement('iframe');
    frame.className = 'sc-frame'; frame.title = 'Page'; frame.src = name + '.html'; frame.dataset.page = name;
    frame.onload = loaded;
    cover(true); document.body.appendChild(frame); frame.focus();
  }
  const leave = () => { if (history.state && history.state.page) history.back(); else close(); };
  function loaded() {
    let path, doc;
    try { path = frame.contentWindow.location.pathname; doc = frame.contentDocument; if (path === 'blank') throw 0; }
    catch (e) { location.assign(frame.dataset.page + '.html'); return; }   // the Access login (or anything else) refuses a frame: load it normally
    const name = nameOf(path);
    if (!PAGES.includes(name)) { leave(); return; }
    frame.dataset.page = name; document.title = doc.title;
    doc.addEventListener('click', clicked, true);
  }
  function clicked(e) {
    const a = e.target.closest && e.target.closest('a[href]');
    if (!a || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target || a.getAttribute('href').startsWith('#') || a.origin !== location.origin) return;
    const name = nameOf(a.pathname);
    if (name === '' || name === 'index') { if (frame) { e.preventDefault(); leave(); } return; }
    if (!PAGES.includes(name) || (!frame && !keep())) return;
    e.preventDefault();
    if (frame) frame.dataset.page = name;
    history[frame ? 'replaceState' : 'pushState']({ page: name }, '', '#' + name);
    show(name);
  }
  document.addEventListener('click', clicked, true);
  addEventListener('popstate', e => { if (e.state && PAGES.includes(e.state.page)) show(e.state.page); else close(); });
  // reloaded while another page was shown: nothing is playing any more, so load that page itself
  if (PAGES.includes(location.hash.slice(1))) location.replace(location.hash.slice(1) + '.html');
};
