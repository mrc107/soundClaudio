// The read-only collection site: the worker (login, friend list, headers) and the page logic.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const ISS = 'https://team.cloudflareaccess.com', AUD = 'aud-123';
const FRIENDS = JSON.stringify({ 'Anna@Example.com': ['collection'], 'bob@example.com': ['space', 'news'], 'cara@example.com': ['collection', 'space'] });
const env0 = { TEAM_DOMAIN: ISS, POLICY_AUD: AUD, FRIENDS };
const enc = o => Buffer.from(typeof o === 'string' ? o : JSON.stringify(o)).toString('base64url');

let keys;   // one key pair for the whole file: worker/index.mjs caches the Access keys at module level
async function setup() {
  const { handle } = await import('../worker/viewer.mjs?' + Math.random());
  const pair = keys = keys || await crypto.subtle.generateKey({ name: 'RSASSA-PKCS1-v1_5', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify']);
  const jwk = { ...(await crypto.subtle.exportKey('jwk', pair.publicKey)), kid: 'k1', alg: 'RS256', use: 'sig' };
  const sign = async (payload, { tamper = false } = {}) => {
    const body = enc({ alg: 'RS256', kid: 'k1' }) + '.' + enc(payload);
    const sig = Buffer.from(await crypto.subtle.sign('RSASSA-PKCS1-v1_5', pair.privateKey, new TextEncoder().encode(body))).toString('base64url');
    return body + '.' + (tamper ? sig.slice(0, -4) + 'AAAA' : sig);
  };
  const assetCalls = [];
  const ASSETS = { async fetch(req) {
    assetCalls.push(req.url);
    const p = new URL(req.url).pathname;
    if (p === '/news' || p === '/data/news.json' || p === '/ui/tracker/tracker.js') return new Response('news');
    if (p === '/ui/sound.css') return new Response('css');
    if (/^\/get(\.html$|$|\/)/.test(p)) return new Response('get');
    if (p === '/home' || p === '/collection' || p === '/shelves') {
      if (req.headers.get('If-None-Match') === '"v1"') return new Response(null, { status: 304, headers: { ETag: '"v1"' } });
      return new Response('<html>page</html>', { headers: { 'Content-Type': 'text/html', ETag: '"v1"', 'Cache-Control': 'public, max-age=999' } });
    }
    if (p === '/data/collection.json') return new Response('{"records":[]}', { headers: { 'Content-Type': 'application/json' } });
    if (p === '/covers/1.jpg') return new Response('jpg', { headers: { 'Content-Type': 'image/jpeg' } });
    return new Response('nope', { status: 404 });
  } };
  const fetchMock = async url => String(url).endsWith('/cdn-cgi/access/certs') ? new Response(JSON.stringify({ keys: [jwk] })) : new Response('x', { status: 500 });
  const good = (email = 'anna@example.com') => ({ iss: ISS, aud: [AUD], exp: Math.floor(Date.now() / 1000) + 600, email });
  const call = (token, { method = 'GET', url = 'https://v.example/', e = {}, headers = {} } = {}) =>
    handle(new Request(url, { method, headers: { ...(token ? { 'Cf-Access-Jwt-Assertion': token } : {}), ...headers } }), { ...env0, ASSETS, ...e }, fetchMock);
  return { sign, call, good, assetCalls };
}

const CSP_PARTS = ["default-src 'none'", "script-src 'self'", "style-src 'self' 'unsafe-inline'", "img-src 'self' https:", "font-src 'self'", "connect-src 'self'",
  "frame-src 'self' https://bandcamp.com https://www.youtube-nocookie.com https://www.youtube.com https://w.soundcloud.com", 'media-src https:', "base-uri 'none'", "form-action 'none'", "frame-ancestors 'self'"];
function assertSecure(r, label, parts = CSP_PARTS) {
  const h = r.headers;
  assert.ok(h.get('Cache-Control'), label + ' cache-control');
  assert.equal(h.get('X-Robots-Tag'), 'noindex, nofollow', label);
  assert.equal(h.get('X-Content-Type-Options'), 'nosniff', label);
  assert.equal(h.get('Referrer-Policy'), 'strict-origin-when-cross-origin', label);
  assert.equal(h.get('Content-Security-Policy'), parts.join('; '), label);
}

test('worker: a friend with the collection switch gets the page, with security headers', async () => {
  const { call, sign, good } = await setup();
  const r = await call(await sign(good()));
  assert.equal(r.status, 200);
  assert.equal(await r.text(), '<html>page</html>');
  assertSecure(r, '200');
  assert.equal(r.headers.get('Cache-Control'), 'private, no-cache');       // the asset's own public cache header is replaced
  assert.equal(r.headers.get('Content-Type'), 'text/html');
  assert.equal(r.headers.get('ETag'), '"v1"');
});

test('worker: upper-case email in the token and in FRIENDS both work', async () => {
  const { call, sign, good } = await setup();
  assert.equal((await call(await sign(good('ANNA@EXAMPLE.COM')))).status, 200);
  assert.equal((await call(await sign(good('  anna@example.com ')))).status, 200);
});

test('worker: no token, tampered, expired, wrong audience, wrong issuer: 401 and nothing is served', async () => {
  const { call, sign, good, assetCalls } = await setup();
  const noExp = good(); delete noExp.exp;
  for (const t of [null, await sign(noExp), await sign(good(), { tamper: true }), await sign({ ...good(), exp: 1 }), await sign({ ...good(), aud: ['other'] }), await sign({ ...good(), iss: 'https://evil.example' })]) {
    const r = await call(t);
    assert.equal(r.status, 401); assertSecure(r, '401');
    assert.ok((await r.text()).length < 60);
  }
  assert.equal(assetCalls.length, 0);
});

test('worker: covers and data are refused without a login, just like pages', async () => {
  const { call, assetCalls } = await setup();
  for (const p of ['/covers/1.jpg', '/data/collection.json', '/viewer.js', '/nothing']) assert.equal((await call(null, { url: 'https://v.example' + p })).status, 401, p);
  assert.equal(assetCalls.length, 0);
});

test('worker: unknown email, no email (service token): 403 with a friendly text', async () => {
  const { call, sign, good, assetCalls } = await setup();
  const noEmail = good(); delete noEmail.email;
  for (const t of [await sign(good('stranger@example.com')), await sign(noEmail), await sign(good(''))]) {
    const r = await call(t);
    assert.equal(r.status, 403); assertSecure(r, '403');
    const body = await r.text();
    assert.match(body, /Ask Marco/);
    assert.ok(!body.includes('example.com'));
  }
  assert.equal(assetCalls.length, 0);
});

test('worker: "__proto__", "constructor", "toString" as the email are refused, not looked up on the prototype', async () => {
  const { call, sign, good } = await setup();
  for (const e of ['__proto__', 'constructor', 'toString', 'hasOwnProperty']) assert.equal((await call(await sign(good(e)))).status, 403, e);
  // and a FRIENDS file that itself uses such a key does not leak a switch to anybody else
  const e = { FRIENDS: '{"__proto__":["collection"]}' };
  assert.equal((await call(await sign(good('anna@example.com')), { e })).status, 403);
});

test('worker: broken or wrong-shape FRIENDS refuses everybody with 503', async () => {
  const { call, sign, good } = await setup();
  const t = await sign(good());
  for (const f of ['{not json', '[]', 'null', '"x"', '5', '{"anna@example.com":"collection"}', '{"anna@example.com":{"collection":true}}']) {
    const r = await call(t, { e: { FRIENDS: f } });
    assert.equal(r.status, 503, f); assertSecure(r, '503');
    assert.ok(!(await r.text()).includes('anna'));
  }
});

test('worker: each missing setting gives 503 naming the setting, never a value', async () => {
  const { call, sign, good } = await setup();
  const t = await sign(good());
  for (const k of ['TEAM_DOMAIN', 'POLICY_AUD', 'FRIENDS']) {
    const r = await call(t, { e: { [k]: '' } });
    assert.equal(r.status, 503); assertSecure(r, '503 ' + k);
    const body = await r.text();
    assert.ok(body.includes(k));
    assert.ok(!body.includes(AUD) && !body.includes('anna'));
  }
  const r = await call(t, { e: { TEAM_DOMAIN: '', POLICY_AUD: '' } });
  assert.match(await r.text(), /TEAM_DOMAIN, POLICY_AUD/);
});

test('worker: POST, PUT, DELETE, PATCH are 405 with Allow, even without a login; HEAD works', async () => {
  const { call, sign, good, assetCalls } = await setup();
  for (const m of ['POST', 'PUT', 'DELETE', 'PATCH']) {
    for (const t of [null, await sign(good())]) {
      const r = await call(t, { method: m });
      assert.equal(r.status, 405, m); assert.equal(r.headers.get('Allow'), 'GET, HEAD'); assertSecure(r, '405');
    }
  }
  assert.equal(assetCalls.length, 0);
  const h = await call(await sign(good()), { method: 'HEAD' });
  assert.equal(h.status, 200); assertSecure(h, 'HEAD');
});

test('worker: 304 keeps working and still carries the headers; 404 too', async () => {
  const { call, sign, good } = await setup();
  const t = await sign(good());
  const r = await call(t, { headers: { 'If-None-Match': '"v1"' } });
  assert.equal(r.status, 304); assertSecure(r, '304');
  assert.equal(r.headers.get('ETag'), '"v1"');
  const n = await call(t, { url: 'https://v.example/missing' });
  assert.equal(n.status, 404); assertSecure(n, '404'); assert.equal(n.headers.get('Cache-Control'), 'private, no-cache');
});

test('worker: covers may be cached privately for a day, data and pages never', async () => {
  const { call, sign, good } = await setup();
  const t = await sign(good());
  const c = await call(t, { url: 'https://v.example/covers/1.jpg' });
  assert.equal(c.status, 200); assert.equal(c.headers.get('Cache-Control'), 'private, max-age=86400'); assertSecure(c, 'cover');
  const d = await call(t, { url: 'https://v.example/data/collection.json' });
  assert.equal(d.headers.get('Cache-Control'), 'private, no-cache'); assertSecure(d, 'data');
});

test('worker: the email and token never appear in any response header or body', async () => {
  const { call, sign, good } = await setup();
  const t = await sign(good());
  for (const r of [await call(t), await call(t, { url: 'https://v.example/missing' }), await call(await sign(good('x@y.example')))]) {
    const all = [...r.headers].flat().join(' ') + (await r.text());
    assert.ok(!all.includes('anna@example.com') && !all.includes('x@y.example') && !all.includes(t));
  }
});

test('wrangler.viewer.jsonc: name, assets and worker-first, no secrets, no public URLs', () => {
  const raw = fs.readFileSync(path.join(__dirname, '..', 'wrangler.viewer.jsonc'), 'utf8');
  const cfg = JSON.parse(raw.replace(/^\s*\/\/.*$/gm, ''));
  assert.equal(cfg.name, 'soundclaudio-viewer');
  assert.equal(cfg.main, 'worker/viewer.mjs');
  assert.equal(cfg.compatibility_date, '2026-12-01');
  assert.equal(cfg.workers_dev, false); assert.equal(cfg.preview_urls, false);
  assert.deepEqual(cfg.assets, { directory: './viewer/dist', binding: 'ASSETS', run_worker_first: true });
  for (const k of ['TEAM_DOMAIN', 'POLICY_AUD', 'FRIENDS']) assert.ok(raw.includes(k));
  assert.deepEqual(cfg.vars, { OPEN: 'yes' });                                // no secret as a plain variable
});

test('worker: the app\'s own addresses: / and /collection, /shelves; only after the login', async () => {
  const { call, sign, good, assetCalls } = await setup();
  for (const [u, want] of [['/', '/home'], ['/collection', '/collection'], ['/collection/?cube=A1.1', '/collection'], ['/shelves', '/shelves'], ['/shelves/', '/shelves']]) {
    assert.equal((await call(null, { url: 'https://v.example' + u })).status, 401);
    assert.equal(assetCalls.length, 0);
    const r = await call(await sign(good()), { url: 'https://v.example' + u });
    assert.equal(r.status, 200); assert.equal(await r.text(), '<html>page</html>'); assertSecure(r, u);
    assert.equal(new URL(assetCalls.pop()).pathname, want);
  }
});

test('worker: the news switch opens New releases, the collection switch does not, and the other way round', async () => {
  const { call, sign, good, assetCalls } = await setup();
  const anna = await sign(good()), bob = await sign(good('bob@example.com'));      // anna: collection; bob: news
  const news = ['/news', '/news/', '/data/news.json', '/ui/tracker/tracker.js'], coll = ['/collection', '/shelves', '/data/collection.json', '/covers/1.jpg'];
  for (const u of news) {
    const no = await call(anna, { url: 'https://v.example' + u }); assert.equal(no.status, 403, u); assertSecure(no, u);
    const yes = await call(bob, { url: 'https://v.example' + u }); assert.equal(yes.status, 200, u); assertSecure(yes, u);
  }
  for (const u of coll) {
    assert.equal((await call(anna, { url: 'https://v.example' + u })).status, 200, u);
    assert.equal((await call(bob, { url: 'https://v.example' + u })).status, 403, u);
  }
  for (const t of [anna, bob]) assert.equal((await call(t, { url: 'https://v.example/ui/sound.css' })).status, 200);
  const start = await call(bob); assert.equal(start.status, 302); assert.equal(start.headers.get('Location'), '/news');      // the start page is about the collection
  const old = await call(bob, { url: 'https://v.example/tracker' });
  assert.equal(old.status, 302); assert.equal(old.headers.get('Location'), '/news'); assertSecure(old, 'old address');
  assert.equal((await call(anna, { url: 'https://v.example/tracker' })).status, 403);
  assert.deepEqual(await (await call(anna, { url: 'https://v.example/data/switches.json' })).json(), ['collection']);
  assert.deepEqual(await (await call(bob, { url: 'https://v.example/data/switches.json' })).json(), ['news']);
  assetCalls.length = 0;
  for (const u of ['/data/news%2Ejson', '/data/%6eews.json', '//data/news.json', '/data//news.json', '/data%2Fnews.json', '/DATA/news.json', '/News', '/news.html', '/tracker.html', '/data/news.json/'])
    assert.notEqual((await call(anna, { url: 'https://v.example' + u })).status, 200, u);      // no other spelling gets there
  assert.equal(assetCalls.length, 0);
});

test('worker: /get is open to everyone, and nothing else is, however it is spelled', async () => {
  const { call, assetCalls } = await setup();
  for (const u of ['/get', '/get/', '/get/download.js', '/get/ui/sound.css']) {
    const r = await call(null, { url: 'https://v.example' + u, e: { FRIENDS: '' } });
    assert.equal(r.status, 200, u); assert.match(r.headers.get('Content-Security-Policy'), /connect-src https:\/\/api\.github\.com;/); assert.match(r.headers.get('Content-Security-Policy'), /script-src 'self'/); assert.match(r.headers.get('Content-Security-Policy'), /frame-ancestors 'self'/);
  }
  assetCalls.length = 0;
  for (const u of ['/', '/home', '/news', '/collection', '/ui/sound.css', '/data/collection.json', '/get.html', '/getx', '/get/../data/news.json', '/get/%2e%2e/data/news.json', '/get/..%2fdata/news.json',
    '/get//data/news.json', '/get/data/news.json', '/get/ui/../../data/collection.json', '/GET', '/get/covers/1.jpg', '/get/news.json'])
    assert.equal((await call(null, { url: 'https://v.example' + u })).status, 401, u);
  assert.equal((await call(null, { url: 'https://v.example/get', method: 'POST' })).status, 405);
  assert.equal(assetCalls.length, 0);
});

test('worker: OPEN "yes" lets everyone read every page, still read-only and only our files; any other value keeps the login', async () => {
  const { call, assetCalls } = await setup();
  const e = { OPEN: 'yes', TEAM_DOMAIN: '', POLICY_AUD: '', FRIENDS: '' };
  for (const u of ['/', '/collection', '/shelves', '/news', '/data/news.json', '/data/collection.json', '/covers/1.jpg']) assert.equal((await call(null, { url: 'https://v.example' + u, e })).status, 200, u);
  assert.deepEqual(await (await call(null, { url: 'https://v.example/data/switches.json', e })).json(), ['collection', 'news']);
  assertSecure(await call(null, { url: 'https://v.example/shelves', e }), 'open');
  assert.equal((await call(null, { url: 'https://v.example/', method: 'POST', e })).status, 405);
  assert.equal((await call(null, { url: 'https://v.example/data/%6eews.json', e })).status, 404);
  assetCalls.length = 0;
  for (const OPEN of ['', 'no', 'true', undefined]) assert.equal((await call(null, { e: { OPEN } })).status, 401, String(OPEN));
  assert.equal(assetCalls.length, 0);
});

test('worker: one address listed twice with different capitals refuses everybody (it could undo a removal)', async () => {
  const { call, sign, good } = await setup();
  const r = await call(await sign(good()), { e: { FRIENDS: JSON.stringify({ 'Anna@example.com': [], 'anna@example.com': ['collection'] }) } });
  assert.equal(r.status, 503);
});

/* ---------- the page: labClaudio's own Shelves page fed by viewer/site/readonly.js ---------- */
const RO = require('../viewer/site/readonly.js');
const UI = path.join(__dirname, '../labClaudio/arrivals/ui');
const rec = o => ({ id: '1', artist: 'A', title: 'T', label: 'L', catno: 'C', year: '2020', country: 'IT', styles: ['House', 'Dub'], genres: ['Electronic'], cube: 'A1.1', section: 'S', added: '2026-12-06', place: 1, cover: false, bandcamp: '', videos: [], tracks: [], ...o });
const file = () => ({ version: 1, generated: '2026-12-24', cubes: [{ code: 'A1.1', unit: 'A', col: 1, row: 1, sections: ['S', 'Z'] }],
  records: [rec({ id: '2', place: 2, bandcamp: '77', videos: [{ id: 'dQw4w9WgXcQ', title: 'v' }, { id: '"><script>', title: 'x' }] }), rec({ id: '1', tracks: [{ pos: 'A1', title: 'One', artist: '', bpm: 128 }, { pos: 'A2', title: 'Two', artist: 'B', bpm: null }] })] });

test('page data: the published copy becomes the shape the Shelves page reads, in shelf order', () => {
  const d = RO.shelvesData(file());
  assert.deepEqual(d.cubes, [{ code: 'A1.1', unit: 'A', col: 1, row: 1, ids: ['1', '2'], sections: [{ name: 'S', count: 2 }, { name: 'Z', count: 0 }] }]);
  assert.equal(d.releases['1'].release, 'T'); assert.equal(d.releases['1'].added, '2026-12-06'); assert.equal(d.releases['1'].styles, 'House; Dub');
  assert.deepEqual(d.releases['1'].tracks[0], { pos: 'A1', track: 'One', artist: '', bpm: '128', source: '' });
  assert.equal(d.releases['1'].tracks[1].bpm, '');
  assert.throws(() => RO.shelvesData({ version: 2 }));
  const F = require(path.join(UI, 'shelf-filter.js'));                      // the app's own filter code accepts it
  assert.equal(F.trackRows(Object.values(d.releases), F.emptyFilter(), { ...F.emptyTrackFilter(), bpm: F.parseRange('120-130') }).length, 1);
});

test('page data: only safe player ids get through', () => {
  const c = RO.clips(file(), '2');
  assert.match(c.bandcamp, /^https:\/\/bandcamp\.com\/EmbeddedPlayer\/album=77\//);
  assert.deepEqual(c.videos.map(v => v.id), ['dQw4w9WgXcQ']);
  assert.deepEqual(RO.clips(file(), 'nope'), { bandcamp: '', videos: [] });
});

test('page: writes and unknown addresses are refused without any request; the data is asked for once', async () => {
  const asked = [], f = RO.makeFetch(async u => { asked.push(u); return { ok: true, json: async () => file() }; });
  assert.equal((await f('/shelves/move', { method: 'POST', body: '{}' })).status, 405);
  assert.equal((await f('/shelves/undo', { method: 'POST' })).status, 405);
  assert.equal((await f('/shelves/layout')).ok, false);
  assert.equal((await f('https://evil.example/x')).ok, false);
  assert.deepEqual(asked, []);
  assert.equal(Object.keys((await (await f('/shelves/data')).json()).releases).length, 2);
  assert.equal((await (await f('/shelves/clips?id=2')).json()).videos.length, 1);
  assert.deepEqual(asked, ['/data/collection.json']);
});

test('Collection page: the whole collection, in the shape the app\'s page reads', async () => {
  const d = file(); d.records.push(rec({ id: '3', cube: '', place: 0, title: 'No crate yet' }));
  const s = RO.shelvesData(d); assert.equal(s.releases['3'].cube, ''); assert.ok(!s.cubes.some(c => c.ids.includes('3')));      // in List and on the map, in no crate
  const f = RO.makeFetch(async () => ({ ok: true, json: async () => d }));
  const all = await (await f('/api/collection/all')).json(), one = await (await f('/api/collection?page=1')).json();
  assert.equal(all.state, 'ready'); assert.equal(one.pages, 1); assert.deepEqual(one.items, all.items);
  const by = Object.fromEntries(all.items.map(i => [i.id, i]));
  assert.deepEqual([by['1'].tracks, by['1'].with_bpm, by['1'].recorded, by['1'].shelf], [2, 1, true, 'A1.1']);
  assert.deepEqual([by['3'].shelf, by['3'].order, by['3'].recorded], ['', 1e9, false]);
  assert.ok(!Number.isNaN(all.fetched_at));
});

test('New releases page: two questions are answered from the news file, everything else is refused', async () => {
  const c = { id: 'abc', url: 'https://s.example/1', host: 's.example', kind: 'store', title: 'T', catno: '', genres: 'dub', tip: true, first: false, image: '', deejay_url: '', received: '2026-12-20',
    price: '', currency: '', sources: [{ src: 's', tracks: [{ title: 'One', mp3: 'https://s.example/1.mp3', dur: 0 }] }] };
  const asked = [], gs = RO.makeGs(async u => { asked.push(u); return { ok: true, json: async () => ({ version: 1, generated: '2026-12-24', cards: [c] }) }; });
  const l = await gs('api_list');
  assert.equal(l.cards[0].personal, true); assert.equal(l.cards[0].status, 'open'); assert.equal(l.sendOrders, false);
  const s = await gs('api_sources', 'abc'); s[0].tracks.length = 0;                // the page edits what it gets: the copy stays whole
  assert.equal((await gs('api_sources', 'abc'))[0].tracks.length, 1);
  assert.deepEqual(await gs('api_sources', 'nope'), []);
  for (const fn of ['api_act', 'api_setSend', 'api_tracker', 'api_getSettings', 'api_syncPreview', 'api_syncApply']) await assert.rejects(gs(fn, 'abc'), /read-only/);
  assert.deepEqual(asked, ['/data/news.json']);
});
