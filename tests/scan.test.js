// The public scan page (/s/<token>) and the push endpoint the Mac uses (PUT /api/scan/<token>).
const test = require('node:test');
const assert = require('node:assert/strict');

const KEY = 'push-key-123';
const TOKEN = 'abcde23456';
const DATA = { label: 'Yellow Productions', artist: '.g', title: 'The Raw EP',
  tracks: [{ pos: 'A1', title: 'Chicken Coma', bpm: 122.9 }, { pos: 'A2', title: 'Jean-Claude', bpm: null }] };

async function setup(extraEnv = {}) {
  const { handle } = await import('../worker/scan-entry.mjs?' + Math.random());
  const m = new Map();
  const SCAN = { get: async k => m.get(k) ?? null, put: async (k, v) => { m.set(k, v); }, delete: async k => { m.delete(k); } };
  const env = { SCAN, SCAN_PUSH_KEY: KEY, ...extraEnv };
  const req = (method, path, { key = KEY, body } = {}) => handle(new Request('https://site.example' + path, {
    method, headers: { ...(key ? { Authorization: 'Bearer ' + key } : {}), ...(body ? { 'Content-Type': 'application/json' } : {}) },
    body: body === undefined ? undefined : typeof body === 'string' ? body : JSON.stringify(body) }), env);
  return { m, req, env };
}

test('push stores the page and a scan shows it, without any login header', async () => {
  const { req, m } = await setup();
  assert.equal((await req('PUT', '/api/scan/' + TOKEN, { body: DATA })).status, 200);
  assert.ok(m.has(TOKEN));
  const r = await req('GET', '/s/' + TOKEN, { key: null });
  assert.equal(r.status, 200);
  const html = await r.text();
  for (const s of ['Yellow Productions', '.g', 'The Raw EP', 'Chicken Coma', '122.9']) assert.ok(html.includes(s), s);
  assert.match(r.headers.get('content-type'), /text\/html/);
});

test('push is idempotent: the same data twice leaves the same page', async () => {
  const { req, m } = await setup();
  await req('PUT', '/api/scan/' + TOKEN, { body: DATA });
  const first = m.get(TOKEN);
  assert.equal((await req('PUT', '/api/scan/' + TOKEN, { body: DATA })).status, 200);
  assert.equal(m.get(TOKEN), first);
});

test('push needs the key: none, wrong, or not configured', async () => {
  const { req, m } = await setup();
  assert.equal((await req('PUT', '/api/scan/' + TOKEN, { key: null, body: DATA })).status, 401);
  assert.equal((await req('PUT', '/api/scan/' + TOKEN, { key: 'wrong', body: DATA })).status, 401);
  assert.equal((await req('PUT', '/api/scan/' + TOKEN, { key: KEY + 'x', body: DATA })).status, 401);
  assert.equal(m.size, 0);
  const s2 = await setup({ SCAN_PUSH_KEY: undefined });
  assert.equal((await s2.req('PUT', '/api/scan/' + TOKEN, { body: DATA })).status, 503, 'no key set: closed, never open');
});

test('push refuses bad data: extra fields, wrong types, too big, not JSON, bad token', async () => {
  const { req, m } = await setup();
  const put = body => req('PUT', '/api/scan/' + TOKEN, { body }).then(r => r.status);
  assert.equal(await put({ ...DATA, discogs_id: '51366' }), 400, 'unknown top-level field');
  assert.equal(await put({ ...DATA, tracks: [{ pos: 'A1', title: 't', bpm: 1, source: 'x' }] }), 400, 'unknown track field');
  assert.equal(await put({ ...DATA, tracks: [{ pos: 'A1', title: 't', bpm: 'fast' }] }), 400);
  assert.equal(await put({ ...DATA, label: 5 }), 400);
  assert.equal(await put({ ...DATA, label: 'x'.repeat(500) }), 400);
  assert.equal(await put({ ...DATA, tracks: Array(100).fill({ pos: 'A', title: 't', bpm: 100 }) }), 400, 'too many tracks');
  assert.equal(await put('not json'), 400);
  assert.equal((await req('PUT', '/api/scan/short', { body: DATA })).status, 400, 'token shape');
  assert.equal((await req('PUT', '/api/scan/ABCDE23456', { body: DATA })).status, 400, 'upper case');
  assert.equal(m.size, 0);
});

test('page escapes everything: a label with markup cannot run', async () => {
  const { req } = await setup();
  const evil = { ...DATA, label: '<script>alert(1)</script>', artist: '"><img src=x onerror=alert(1)>' };
  await req('PUT', '/api/scan/' + TOKEN, { body: evil });
  const html = await (await req('GET', '/s/' + TOKEN, { key: null })).text();
  assert.ok(!html.includes('<script>alert'), 'raw script tag');
  assert.ok(!html.includes('<img src=x'), 'raw img tag');
  assert.ok(html.includes('&lt;script&gt;'));
});

test('page headers: never cached, not indexed, locked down', async () => {
  const { req } = await setup();
  await req('PUT', '/api/scan/' + TOKEN, { body: DATA });
  const r = await req('GET', '/s/' + TOKEN, { key: null });
  assert.match(r.headers.get('cache-control'), /no-store/);
  assert.match(r.headers.get('x-robots-tag'), /noindex/);
  assert.match(r.headers.get('content-security-policy'), /default-src 'none'/);
  assert.match(r.headers.get('referrer-policy'), /no-referrer/);
  assert.equal(r.headers.get('x-content-type-options'), 'nosniff');
});

test('unknown and malformed tokens look identical (no way to tell what exists)', async () => {
  const { req } = await setup();
  await req('PUT', '/api/scan/' + TOKEN, { body: DATA });
  const a = await req('GET', '/s/zzzzzzzzzz', { key: null }), b = await req('GET', '/s/x', { key: null }), c = await req('GET', '/s/' + TOKEN + '/extra', { key: null });
  for (const r of [a, b, c]) assert.equal(r.status, 404);
  assert.equal(await a.text(), await b.text());
});

test('delete takes the page down; it needs the key too', async () => {
  const { req, m } = await setup();
  await req('PUT', '/api/scan/' + TOKEN, { body: DATA });
  assert.equal((await req('DELETE', '/api/scan/' + TOKEN, { key: null })).status, 401);
  assert.ok(m.has(TOKEN));
  assert.equal((await req('DELETE', '/api/scan/' + TOKEN)).status, 200);
  assert.equal((await req('GET', '/s/' + TOKEN, { key: null })).status, 404);
});

test('other methods and a missing store are refused cleanly', async () => {
  const { req } = await setup();
  assert.equal((await req('POST', '/s/' + TOKEN, { key: null, body: {} })).status, 405);
  assert.equal((await req('GET', '/api/scan/' + TOKEN)).status, 405);
  const noKv = await setup({ SCAN: undefined });
  assert.equal((await noKv.req('GET', '/s/' + TOKEN, { key: null })).status, 503);
});

test('the public worker has no way into the tracker: /api/rpc is just a 404 there', async () => {
  const { req } = await setup();
  assert.equal((await req('POST', '/api/rpc', { body: { fn: 'arr_box', args: [] } })).status, 404);
  assert.equal((await req('GET', '/', { key: null })).status, 404);
});

test('the login-protected worker no longer serves scan pages', async () => {
  const { handle } = await import('../worker/index.mjs?' + Math.random());
  const r = await handle(new Request('https://site.example/s/' + TOKEN), { SCAN: { get: async () => JSON.stringify(DATA) }, SCAN_PUSH_KEY: KEY });
  assert.equal(r.status, 404);
});

test('HEAD works for link previewers, and a damaged stored value reads as not found', async () => {
  const { req, m } = await setup();
  await req('PUT', '/api/scan/' + TOKEN, { body: DATA });
  assert.equal((await req('HEAD', '/s/' + TOKEN, { key: null })).status, 200);
  m.set(TOKEN, '{broken');
  assert.equal((await req('GET', '/s/' + TOKEN, { key: null })).status, 404);
});
