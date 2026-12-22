/**
 * The PUBLIC worker (djadmin-scan): only the QR scan pages. No login in front of it, so it holds nothing but the scan data:
 * no API_KEY, no BACKEND_URL, no Access settings. Bindings: KV SCAN, secret SCAN_PUSH_KEY. Config: wrangler.scan.jsonc.
 * The login-protected site and its Apps Script key live in the other worker (worker/index.mjs).
 */
import { handleScan } from './scan.mjs';

export async function handle(request, env) {
  return (await handleScan(request, env)) || new Response('Not found', { status: 404, headers: { 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' } });
}

export default { fetch: (request, env) => handle(request, env) };
