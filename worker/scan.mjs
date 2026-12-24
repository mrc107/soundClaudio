/**
 * Public scan page: /s/<token> shows label, artist, title and BPM per track for one record (opened from a QR on a label).
 * The Mac pushes the data with PUT /api/scan/<token> (Authorization: Bearer SCAN_PUSH_KEY); DELETE takes a page down.
 * Both paths sit outside the Access login on purpose (see DECISIONS.md); the push key is the only credential, and it is NOT
 * the Apps Script key. Storage: KV namespace bound as SCAN, key = token, value = the JSON below.
 * Nothing else is ever stored or shown: unknown fields are refused, not stripped, so a Mac-side bug shows up as a 400.
 */

const TOKEN = /^[a-z2-7]{10}$/;
const TEXT_MAX = 120, TRACKS_MAX = 60, BODY_MAX = 20e3;
const TOP = ['label', 'artist', 'title', 'tracks'], TRK = ['pos', 'title', 'bpm'];

const SECURITY = {
  'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow', 'Referrer-Policy': 'no-referrer', 'X-Content-Type-Options': 'nosniff',
  'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
};
const reply = (body, status, type) => new Response(body, { status, headers: { ...SECURITY, 'Content-Type': type } });
const json = (obj, status = 200) => reply(JSON.stringify(obj), status, 'application/json');
const NOT_FOUND = () => reply('Not found', 404, 'text/plain;charset=utf-8');          // one body for every miss: nothing to tell tokens apart

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const sameKeys = (o, keys) => o && typeof o === 'object' && !Array.isArray(o) && Object.keys(o).length === keys.length && keys.every(k => k in o);
const text = v => typeof v === 'string' && v.length <= TEXT_MAX;

/** The clean object for a valid body, or null. Exact keys, exact types, bounded sizes. */
export function validScan(b) {
  if (!sameKeys(b, TOP) || !text(b.label) || !text(b.artist) || !text(b.title)) return null;
  if (!Array.isArray(b.tracks) || b.tracks.length > TRACKS_MAX) return null;
  for (const t of b.tracks) {
    if (!sameKeys(t, TRK) || !text(t.pos) || !text(t.title)) return null;
    if (t.bpm !== null && !(typeof t.bpm === 'number' && t.bpm >= 20 && t.bpm <= 400)) return null;
  }
  return { label: b.label, artist: b.artist, title: b.title, tracks: b.tracks.map(t => ({ pos: t.pos, title: t.title, bpm: t.bpm })) };
}

/** Constant-time check of the bearer key (both sides hashed first, so length does not leak). */
async function keyOk(request, env) {
  const given = (request.headers.get('Authorization') || '').replace(/^Bearer /, '');
  const h = async s => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
  const [a, b] = [await h(given), await h(String(env.SCAN_PUSH_KEY))];
  let d = 0; for (let i = 0; i < a.length; i++) d |= a[i] ^ b[i];
  return d === 0;
}

export function page(d) {
  const rows = d.tracks.map(t => `<tr><td>${esc(t.pos)}</td><td>${esc(t.title)}</td><td class="b">${t.bpm === null ? '–' : esc(t.bpm.toFixed(1))}</td></tr>`).join('');
  return `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>${esc(d.artist)} – ${esc(d.title)}</title>
<style>:root{color-scheme:dark;--paper:#141519;--stock:#1D1F25;--ink:#ECEDEF;--ink-2:#A2A5AD;--rule:#31343C;--accent:#5CD0C8}
body{margin:0;padding:24px max(5vw,16px);background:var(--paper);color:var(--ink);font:15px/1.45 "Fira Sans",system-ui,-apple-system,"Segoe UI",sans-serif;max-width:560px;-webkit-font-smoothing:antialiased}
h1{font:600 26px/1.15 "Fira Sans Condensed","Arial Narrow",system-ui,sans-serif;margin:0 0 6px}
.a{color:var(--ink-2);margin:0 0 2px}.l{color:var(--accent);font:600 16px "Fira Sans Condensed","Arial Narrow",system-ui,sans-serif;margin:0 0 20px}
table{width:100%;border-collapse:collapse;background:var(--stock);border:1px solid var(--rule);border-radius:12px;overflow:hidden}
td{padding:11px 12px;border-top:1px solid var(--rule)}tr:first-child td{border-top:0}td:first-child{color:var(--ink-2);width:3em}
.b{text-align:right;font:600 16px "Fira Sans Condensed","Arial Narrow",system-ui,sans-serif;font-variant-numeric:tabular-nums}
.f{margin:18px 0 0;color:var(--ink-2);font-size:12px}</style></head>
<body><p class="a">${esc(d.artist)}</p><h1>${esc(d.title)}</h1><p class="l">${esc(d.label)}</p>
<table><caption hidden>Tracks and BPM</caption><tbody>${rows}</tbody></table><p class="f">soundClaudio</p></body></html>`;
}

/** Handles /s/* and /api/scan/*; returns null for any other path so the caller can carry on. */
export async function handleScan(request, env) {
  const url = new URL(request.url);
  const m = /^\/(s|api\/scan)\/([^/]*)$/.exec(url.pathname);
  if (!m) return url.pathname.startsWith('/s/') || url.pathname.startsWith('/api/scan/') ? NOT_FOUND() : null;
  const [, kind, token] = m;

  if (kind === 's') {
    if (request.method !== 'GET' && request.method !== 'HEAD') return json({ ok: false, error: 'GET only' }, 405);
    if (!env.SCAN) return json({ ok: false, error: 'scan store not configured' }, 503);
    if (!TOKEN.test(token)) return NOT_FOUND();
    const raw = await env.SCAN.get(token);
    let d = null; try { d = raw ? JSON.parse(raw) : null; } catch (e) { /* a damaged value reads as missing */ }
    return d ? reply(page(d), 200, 'text/html;charset=utf-8') : NOT_FOUND();
  }

  if (request.method !== 'PUT' && request.method !== 'DELETE') return json({ ok: false, error: 'PUT or DELETE only' }, 405);
  if (!env.SCAN_PUSH_KEY || !env.SCAN) return json({ ok: false, error: 'scan push not configured' }, 503);
  if (!(await keyOk(request, env))) return json({ ok: false, error: 'unauthorized' }, 401);
  if (!TOKEN.test(token)) return json({ ok: false, error: 'bad token' }, 400);
  if (request.method === 'DELETE') { await env.SCAN.delete(token); return json({ ok: true }); }
  let data;
  try {
    const t = await request.text();
    if (t.length > BODY_MAX) return json({ ok: false, error: 'too large' }, 413);
    data = validScan(JSON.parse(t));
  } catch (e) { data = null; }
  if (!data) return json({ ok: false, error: 'bad data' }, 400);
  await env.SCAN.put(token, JSON.stringify(data));
  return json({ ok: true });
}
