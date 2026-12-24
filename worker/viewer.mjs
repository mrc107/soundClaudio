// The read-only collection site: every request (pages, data, covers) passes through here.
// Order: settings -> method -> Access login -> friend list -> the static file. Nothing is logged or echoed back.
import { accessProblem } from './index.mjs';

const PAGE_CACHE = 'private, no-cache';
const COVER_CACHE = 'private, max-age=86400';
// Styles may be inline because labClaudio's Shelves page uses style attributes; scripts may not.
const CSP = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; font-src 'self'; connect-src 'self'; " +
  "frame-src https://bandcamp.com https://www.youtube-nocookie.com; base-uri 'none'; form-action 'none'; frame-ancestors 'none'";

function secure(headers, cache) {
  headers.set('Cache-Control', cache);
  headers.set('X-Robots-Tag', 'noindex, nofollow');
  headers.set('X-Content-Type-Options', 'nosniff');
  headers.set('Referrer-Policy', 'strict-origin-when-cross-origin');   // YouTube embeds fail (error 153) with no referrer
  headers.set('Content-Security-Policy', CSP);
  return headers;
}

function text(body, status, extra = {}) {
  const h = secure(new Headers({ 'Content-Type': 'text/plain; charset=utf-8', ...extra }), PAGE_CACHE);
  return new Response(body, { status, headers: h });
}

/** Parse FRIENDS into a lower-cased map, or null when it is broken, the wrong shape, or lists one address twice. */
function parseFriends(raw) {
  let obj;
  try { obj = JSON.parse(raw); } catch (e) { return null; }
  if (!obj || typeof obj !== 'object' || Array.isArray(obj)) return null;
  const map = Object.create(null);
  for (const k of Object.keys(obj)) {
    const email = k.trim().toLowerCase();
    if (!Array.isArray(obj[k]) || email in map) return null;
    map[email] = obj[k];
  }
  return map;
}

function tokenEmail(request) {          // only called after accessProblem said the token is genuine
  try {
    const p = request.headers.get('Cf-Access-Jwt-Assertion').split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
    const e = JSON.parse(atob(p.padEnd(Math.ceil(p.length / 4) * 4, '='))).email;
    return typeof e === 'string' ? e.trim().toLowerCase() : '';
  } catch (e) { return ''; }
}

export async function handle(request, env, fetchImpl = fetch) {
  const missing = ['TEAM_DOMAIN', 'POLICY_AUD', 'FRIENDS'].filter(k => !env[k]);       // names only, never values
  if (missing.length) return text('Not set up yet. Missing: ' + missing.join(', '), 503);
  const friends = parseFriends(env.FRIENDS);
  if (!friends) return text('Not set up yet. FRIENDS is not valid.', 503);
  if (request.method !== 'GET' && request.method !== 'HEAD') return text('Read only.', 405, { Allow: 'GET, HEAD' });
  if (await accessProblem(request, env, fetchImpl)) return text('Please sign in.', 401);
  const email = tokenEmail(request);
  const list = email && Object.hasOwn(friends, email) ? friends[email] : null;
  if (!list || !list.includes('collection')) return text('This collection is not open to your address. Ask Marco.', 403);

  const url = new URL(request.url);
  if (/^\/collection\/?$/.test(url.pathname)) url.pathname = '/';          // the address friends get
  const res = await env.ASSETS.fetch(new Request(url, request));
  const isCover = url.pathname.startsWith('/covers/') && res.status === 200;
  const headers = secure(new Headers(res.headers), isCover ? COVER_CACHE : PAGE_CACHE);
  return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
}

export default { fetch: (request, env) => handle(request, env) };
