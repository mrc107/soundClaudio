// The website must look like labClaudio: same tokens (dark theme, one purple accent), same fonts, and nothing left of the old orange/Archivo look.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const K = require('../site/inbox-keys.js');

const read = p => fs.readFileSync(path.join(__dirname, '..', p), 'utf8');
const site = read('site/sound.css');
const PAGES = ['hub', 'index', 'arrivals', 'settings', 'totals'];
const NAMES = ['paper', 'stock', 'ink', 'ink-2', 'rule', 'accent', 'accent-ink', 'accent-soft', 'ok', 'ok-soft', 'warn', 'warn-soft', 'bad', 'bad-soft'];
const val = (css, n) => (css.match(new RegExp('--' + n + ':\\s*(#[0-9a-fA-F]{6})')) || [])[1];

test('tokens equal labClaudio\'s dark theme (skipped when the labClaudio folder is not checked out)', t => {
  const f = path.join(__dirname, '../labClaudio/arrivals/ui/sound.css');
  if (!fs.existsSync(f)) return t.skip('labClaudio not present');
  const app = fs.readFileSync(f, 'utf8');
  const dark = app.slice(app.indexOf('[data-theme="dark"],[data-theme="dark"]{'), app.indexOf('/* a light island'));
  for (const n of NAMES) assert.equal(val(site, n).toLowerCase(), val(dark, n).toLowerCase(), '--' + n);
  assert.match(site, /--font:"Fira Sans"/);
  assert.match(site, /--cond:"Fira Sans Condensed"/);
});

test('every page loads the shared tokens and the Fira fonts, and keeps nothing of the old look', () => {
  for (const p of PAGES) {
    const h = read(`site/${p}.html`);
    assert.match(h, /<link rel="stylesheet" href="sound\.css">/, p);
    assert.match(h, /family=Fira\+Sans:wght@400;500;600&family=Fira\+Sans\+Condensed/, p);
    assert.doesNotMatch(h, /Archivo/, p + ': old font');
    assert.doesNotMatch(h, /#ff6a1a|#f1ebe2|#141210|#1d1a17|#2e2924/i, p + ': old colour');
  }
});

test('contrast: text and the accent on every surface the pages use is at least 4.5:1', () => {
  const c = n => val(site, n);
  for (const bg of ['paper', 'stock']) for (const fg of ['ink', 'ink-2', 'accent', 'ok', 'warn', 'bad'])
    assert.ok(K.contrast(c(fg), c(bg)) >= 4.5, `${fg} on ${bg}: ${K.contrast(c(fg), c(bg)).toFixed(2)}`);
  assert.ok(K.contrast(c('accent-ink'), c('accent')) >= 4.5, 'button text on the accent');
  const raise = (site.match(/--raise:\s*(#[0-9a-fA-F]{6})/) || [])[1];
  for (const fg of ['ink', 'ink-2', 'accent']) assert.ok(K.contrast(c(fg), raise) >= 4.5, fg + ' on a raised button');
});
