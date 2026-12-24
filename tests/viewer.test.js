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
    if (p === '/' || p === '/index.html') {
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

const CSP_PARTS = ["default-src 'none'", "script-src 'self'", "style-src 'self' 'unsafe-inline'", "img-src 'self'", "font-src 'self'", "connect-src 'self'",
  'frame-src https://bandcamp.com https://www.youtube-nocookie.com', "base-uri 'none'", "form-action 'none'", "frame-ancestors 'none'"];
function assertSecure(r, label) {
  const h = r.headers;
  assert.ok(h.get('Cache-Control'), label + ' cache-control');
  assert.equal(h.get('X-Robots-Tag'), 'noindex, nofollow', label);
  assert.equal(h.get('X-Content-Type-Options'), 'nosniff', label);
  assert.equal(h.get('Referrer-Policy'), 'strict-origin-when-cross-origin', label);
  assert.equal(h.get('Content-Security-Policy'), CSP_PARTS.join('; '), label);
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

test('worker: unknown email, other switches only, no email (service token): 403 with a friendly text', async () => {
  const { call, sign, good, assetCalls } = await setup();
  const noEmail = good(); delete noEmail.email;
  for (const t of [await sign(good('stranger@example.com')), await sign(good('bob@example.com')), await sign(noEmail), await sign(good(''))]) {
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
  assert.ok(!cfg.vars);
});

test('worker: /collection is the page, and only after the login', async () => {
  const { call, sign, good, assetCalls } = await setup();
  for (const u of ['https://v.example/collection', 'https://v.example/collection/?cube=A1.1']) {
    assert.equal((await call(null, { url: u })).status, 401);
    assert.equal(assetCalls.length, 0);
    const r = await call(await sign(good()), { url: u });
    assert.equal(r.status, 200); assert.equal(await r.text(), '<html>page</html>'); assertSecure(r, u);
    assert.equal(new URL(assetCalls.pop()).pathname, '/');
  }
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
