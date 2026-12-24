// The public download page: which release files its buttons get.
const test = require('node:test');
const assert = require('node:assert/strict');
const { pick } = require('../download/download.js');
const at = (n, tag = 'v0.4.0') => ({ name: n, size: 197667911, browser_download_url: `https://github.com/mrc107/labclaudio/releases/download/${tag}/${n}` });
const rel = o => ({ tag_name: 'v0.4.0', published_at: '2027-01-02T00:00:00Z', draft: false, prerelease: false,
  assets: ['Install-labClaudio-0.4.0.zip', 'Install-labClaudio-0.4.0.zip.sha256', 'labClaudio-0.4.0.zip', 'labClaudio-legacy-0.4.0.zip', 'soundClaudio-app-0.4.0-arm64.zip', 'soundClaudio-app-0.4.0-arm64.zip.sha256', 'soundClaudio-app-0.4.0-x86_64.zip'].map(n => at(n)), ...o });

test('download page: each button gets the right file of the newest release', () => {
  const r = pick(rel());
  assert.equal(r.version, '0.4.0');
  assert.match(r.files.arm.url, /soundClaudio-app-0\.4\.0-arm64\.zip$/); assert.match(r.files.intel.url, /x86_64\.zip$/); assert.match(r.files.old.url, /Install-labClaudio-0\.4\.0\.zip$/);
  assert.equal(r.files.arm.size, '198 MB');
});
test('download page: drafts, test versions, errors and foreign links are not used', () => {
  for (const bad of [null, {}, { message: 'rate limit' }, rel({ draft: true }), rel({ prerelease: true }), rel({ tag_name: 'v1-beta' }), rel({ assets: null })]) assert.equal(pick(bad), null);
  const f = pick(rel({ assets: [{ ...at('soundClaudio-app-0.4.0-arm64.zip'), browser_download_url: 'https://evil.example/soundClaudio-app-0.4.0-arm64.zip' }] }));
  assert.deepEqual(f.files, {});                                             // the button keeps opening GitHub's page
});
