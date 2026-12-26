// The private pages in a real headless Chrome at phone width (375 px), with a local server and made-up data.
// Also the player that goes on while another page is shown (site/shell.js). Skipped without Chrome or the labClaudio folder.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');

const helper = path.join(__dirname, '../labClaudio/arrivals/tests/js/chrome.cjs');
const C = fs.existsSync(helper) ? require(helper) : null;
const skip = C ? C.skip : 'labClaudio not present';

const LONG = 'Averyveryveryveryverylongcataloguenumberwithoutanyspace0001';
const release = (i, status) => ({ row: i + 2, key: 'k' + i, status, artist: 'Example Artist With A Long Name', title: 'Invented Title ' + LONG, catno: LONG, label: 'Imaginary Recordings', price: '12.50 EUR',
  best_price: '11.00 EUR', best_shop: 'shop.example', order_date: '2026-01-02', arrived_date: '2026-01-09', release_date: '2026-02-01', discogs: 'https://example.invalid/r', order_link: 'https://example.invalid/o', notes: LONG });
const line = i => ({ row: i + 2, key: 'k' + i, as_written: LONG, release: i ? 'Example Artist - ' + LONG : '', paid: 1234.5, expected: 999.25, diff: 235.25, approx: true, hasStore: true });
const DATA = origin => ({
  api_list: { sendOrders: false, cards: [0, 1].map(i => ({ id: 'c' + i, status: 'open', title: 'Example Artist - ' + LONG, context: LONG, subject: LONG, host: 'a-very-long-shop-name.example.invalid',
    url: 'https://example.invalid/' + i, catno: LONG, genres: 'house / techno', received: '2026-01-0' + (2 - i), price: '12.5', currency: 'EUR', priority: 0, personal: true, notes: LONG })) },
  api_sources: [{ src: 'shop', tracks: [{ mp3: origin + '/clip.wav', title: LONG, dur: 60 }] }],
  api_tracker: { releases: ['ordered', 'arrived', 'paid', 'collected'].map(release), totali: [{ date: '2026-01-05', link: 'https://example.invalid/t', total_stated: '12345.50', special_total: '2345.00', diff_vs_tot: '-123.45', unmatched: LONG + ', ' + LONG }] },
  arr_box: [{ key: 'a', artist: 'Example Artist', title: LONG, label: 'Imaginary', catno: LONG, source: 'pending order', include: true, copies: 1, discogs_id: '12345', discogs_title: LONG + ' ' + LONG, note: LONG, result: '' }],
  arr_prices: { a: { paid: 1234.5, expected: 999, diff: 235.5, copies: 2 } },
  arr_search: { results: [{ id: '12345', title: 'Example - ' + LONG, catno: LONG, year: '2026', country: 'IT', format: 'Vinyl', thumb: '' }] },
  tot_data: { diff: 1234.5, compared: 2, n: 2, weeks: [{ date: '2026-01-05', total_stated: 12345.5, n: 2, sum_items: 2469, compared: 1, diff: 235.25, link: 'https://example.invalid/t', items: [line(0), line(1)] }] },
  api_getSettings: { saved: false, shops: [{ email: 'a-very-long-address-for-promos@' + 'long-shop-name.example.invalid', name: LONG, order: 'web', cart: 'shopify' }], tasteLabels: [LONG], personalWord: LONG, discogsUser: LONG },
  api_backfillState: { loadedBack: '2025-12-01', job: null, last: { message: LONG } },
  api_act: { archived: [], sent: false },
});

function wav() {                                                        // 60 s of silence
  const n = 8000 * 60, b = Buffer.alloc(44 + n, 128);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(8000, 24); b.writeUInt32LE(8000, 28); b.writeUInt16LE(1, 32); b.writeUInt16LE(8, 34); b.write('data', 36); b.writeUInt32LE(n, 40);
  return b;
}

const calls = [], blocked = new Set();
let server, origin, B;
const sleep = ms => new Promise(r => setTimeout(r, ms));

test.before(async () => {
  if (skip) return;
  server = http.createServer((req, res) => {
    const p = new URL(req.url, 'http://x').pathname;
    if (p === '/api/rpc') {
      let body = ''; req.on('data', d => body += d); req.on('end', () => {
        const { fn } = JSON.parse(body); calls.push(fn);
        res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(JSON.stringify({ ok: true, result: DATA(origin)[fn] ?? {} }));
      });
      return;
    }
    if (p === '/clip.wav') { res.writeHead(200, { 'Content-Type': 'audio/wav' }); return res.end(wav()); }
    const file = path.join(__dirname, '../site', p === '/' ? 'index.html' : path.basename(p));
    if (!fs.existsSync(file)) { res.writeHead(404); return res.end(); }
    const type = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css' }[path.extname(file)] || 'application/octet-stream';
    res.writeHead(200, { 'Content-Type': type, ...(blocked.has(p) ? { 'X-Frame-Options': 'DENY' } : {}) }); res.end(fs.readFileSync(file));
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  origin = 'http://127.0.0.1:' + server.address().port;
  B = await C.chrome();
  await B.cdp('Network.enable');
  await B.cdp('Network.setBlockedURLs', { urls: ['https://*', '*127.0.0.1:8766*'] });     // nothing leaves this computer
  await B.cdp('Emulation.setDeviceMetricsOverride', { width: 375, height: 700, deviceScaleFactor: 2, mobile: true });
});
test.after(() => { if (B) B.close(); if (server) { server.close(); server.closeAllConnections(); } });

const open = async p => { await B.go('about:blank'); await B.go(origin + '/' + p); };
// Anything wider than the phone: the page itself, or a box that sticks out and is not inside a row meant to scroll (chips, players).
const WIDE = `(w => { const d = w.document, out = [];
  if (d.documentElement.scrollWidth > 375) out.push('page ' + d.documentElement.scrollWidth);
  for (const e of d.body.querySelectorAll('*')) { const r = e.getBoundingClientRect(); if (!r.width || r.right <= 375.5) continue;
    let p = e, scrolls = false; while ((p = p.parentElement) && p !== d.body) if (/auto|scroll|hidden/.test(w.getComputedStyle(p).overflowX)) scrolls = true;
    if (!scrolls) out.push(e.tagName + '.' + e.className + ' ' + Math.round(r.right)); }
  return out.slice(0, 8).join(' | '); })`;
const fits = async (what, win = 'window') => assert.equal(await B.ev(`${WIDE}(${win})`), '', what);

for (const p of ['index.html', 'arrivals.html', 'totals.html', 'settings.html', 'hub.html']) {
  test('375 px: ' + p + ' has no sideways scroll', { skip }, async () => {
    await open(p);
    if (p === 'index.html') { await B.ev(`document.querySelector('.card .ctx').click()`); await sleep(300); }
    if (p === 'arrivals.html') { await B.ev(`document.querySelector('#q').value = 'x'; findOther()`); await sleep(200); }
    if (p === 'totals.html') await B.ev(`document.querySelector('details').open = true`);
    await fits(p);
  });
}

test('375 px: the Tracker view and its weekly totals fit', { skip }, async () => {
  await open('index.html');
  await B.ev(`document.querySelector('#vTracker').click()`); await sleep(300);
  await fits('tracker');
  await B.ev(`document.querySelector('[data-t="totali"]').click()`);
  await fits('tracker totals');
  assert.equal(await B.ev(`[...document.querySelectorAll('.tot > *')].filter(e => e.scrollWidth > e.clientWidth + 1).length`), 0, 'no column spills into the next');
});

const AU = `document.getElementById('au')`, FR = `document.querySelector('.sc-frame')`;
const link = (name, doc = 'document') => B.ev(`[...${doc}.querySelectorAll('a')].find(a => a.getAttribute('href') === '${name}.html').click()`);
const waitFor = async (js, what) => { for (let i = 0; i < 40; i++) { if (await B.ev(js)) return; await sleep(100); } assert.fail('timed out: ' + what); };
const playing = async () => {
  await open('index.html');
  await B.ev(`document.querySelector('.card .ctx').click()`);
  await waitFor(`!!document.querySelector('.trk')`, 'tracks');
  await B.ev(`document.querySelector('.trk').click()`);
  await waitFor(`${AU}.currentTime > 0 && !${AU}.paused`, 'playing');
};
const framed = name => waitFor(`(() => { try { const w = ${FR}.contentWindow; return w.location.pathname === '/${name}.html' && w.document.readyState === 'complete'; } catch (e) { return false; } })()`, name + ' in the frame');

test('music goes on while the other pages are shown, and Back returns to the inbox', { skip }, async () => {
  await playing();
  await B.ev(`window.stays = 1`);
  await link('arrivals');
  await framed('arrivals');
  await sleep(300);
  await fits('framed shell'); await fits('arrivals in the frame', `${FR}.contentWindow`);
  assert.equal(await B.ev(`document.querySelector('.deck').getBoundingClientRect().height < 200`), true, 'the player stays small on a phone');
  assert.equal(await B.ev(`Math.round(${FR}.getBoundingClientRect().bottom) <= Math.round(document.querySelector('.deck').getBoundingClientRect().top)`), true, 'the page ends where the player starts');

  calls.length = 0;
  for (const focus of [`document.querySelector('#play').focus()`, `document.activeElement.blur()`]) {
    await B.ev(focus);
    for (const k of ['o', 'w', 's', 'u']) await B.key(k);
  }
  await sleep(200);
  assert.deepEqual(calls.filter(f => f === 'api_act'), [], 'no order action from keys while another page is shown');

  const n = await B.ev(`history.length`);
  await link('totals', `${FR}.contentWindow.document`);
  await framed('totals');
  assert.equal(await B.ev(`history.length`), n, 'switching pages in the frame adds no history');
  await link('index', `${FR}.contentWindow.document`);
  await waitFor(`!${FR}`, 'back to the inbox');
  assert.equal(await B.ev(`window.stays === 1 && !${AU}.paused && !document.querySelector('header').inert`), true);

  await link('settings');
  await framed('settings');
  await B.ev(`history.back()`);
  await waitFor(`!${FR}`, 'Back closes the frame');
  assert.equal(await B.ev(`window.stays === 1 && !${AU}.paused`), true);
});

test('keys pressed in the player never order, also on the inbox itself', { skip }, async () => {
  await playing();
  calls.length = 0;
  await B.ev(`document.querySelector('#play').focus()`);
  for (const k of ['o', 'w', 's']) await B.key(k);
  await sleep(200);
  assert.deepEqual(calls.filter(f => f === 'api_act'), []);
});

test('a page that may not be framed (an expired login) is opened normally', { skip }, async () => {
  await playing();
  await B.ev(`window.stays = 1`);
  blocked.add('/totals.html');
  await link('totals');
  await waitFor(`location.pathname === '/totals.html' && !window.stays`, 'full page load');
  blocked.clear();
});

test('with nothing playing, links load pages as before', { skip }, async () => {
  await open('index.html');
  await link('arrivals');
  await waitFor(`location.pathname === '/arrivals.html'`, 'plain navigation');
});
