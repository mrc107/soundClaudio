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

test('settings history: preview step, confirm/cancel buttons, loop guard', () => {
  assert.match(html, /api_backfillPreview/);
  assert.match(html, /id="histConfirm"[^>]*>Confirm: load it</);
  assert.match(html, /id="histCancel"/);
  assert.match(html, /Next month: /);
  assert.match(html, /\(at least, first pages only\)/);
  assert.match(html, /n > 200/);
  assert.match(html, /two identical answers/);
});

test('after a "Continue loading" run finishes, the state is refreshed so the next press previews again', () => {
  assert.match(html, /else if \(histJob\) \{[^}]*await histRun\(\); await histRefresh\(\);/);
});
