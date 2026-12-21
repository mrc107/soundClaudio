const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, '../site/settings.html'), 'utf8');

test('settings has a History section with an aria-live status and the step loop', () => {
  assert.match(html, /<h2>History<\/h2>/);
  assert.match(html, /Inbox history loaded back to/);
  assert.match(html, /id="histBtn"/);
  assert.match(html, /id="histMsg"[^>]*aria-live="polite"/);
  assert.match(html, /api_backfillState/);
  assert.match(html, /api_backfillStep/);
  assert.match(html, /Load one more month/);
  assert.match(html, /Continue loading/);
});
