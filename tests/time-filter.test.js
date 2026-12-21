const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const T = require('../site/time-filter.js');

const NOW = new Date(2026, 11, 21, 12, 0, 0); // 21 Dec 2026, local time
const ymd = d => d && [d.getFullYear(), d.getMonth() + 1, d.getDate()].join('-');
const range = spec => T.timeRange(spec, NOW);
const at = (y, m, d) => new Date(y, m - 1, d, 12).toISOString();

test('presets: from is now minus the span, to is open', () => {
  const exp = { week: '2026-12-14', month: '2026-11-21', '3months': '2026-9-21', '6months': '2026-6-21', year: '2025-12-21' };
  for (const [p, d] of Object.entries(exp)) {
    const r = range({ preset: p });
    assert.equal(ymd(r.from), d, p);
    assert.equal(r.to, null, p);
  }
});

test('all, unknown preset, missing spec -> no limits', () => {
  for (const s of [{ preset: 'all' }, { preset: 'bogus' }, null, undefined]) assert.deepEqual(range(s), { from: null, to: null });
});

test('custom: 6 months to 3 months ago', () => {
  const r = range({ preset: 'custom', from: { n: 6, unit: 'months' }, to: { n: 3, unit: 'months' } });
  assert.equal(ymd(r.from), '2026-6-21');
  assert.equal(ymd(r.to), '2026-9-21');
});

test('custom: days and weeks', () => {
  const r = range({ preset: 'custom', from: { n: 2, unit: 'weeks' }, to: { n: 3, unit: 'days' } });
  assert.equal(ymd(r.from), '2026-12-7');
  assert.equal(ymd(r.to), '2026-12-18');
});

test('custom: from nearer than to is swapped', () => {
  const r = range({ preset: 'custom', from: { n: 1, unit: 'months' }, to: { n: 6, unit: 'months' } });
  assert.equal(ymd(r.from), '2026-6-21');
  assert.equal(ymd(r.to), '2026-11-21');
});

test('months crossing a year end', () => {
  const now = new Date(2026, 0, 15, 12);
  assert.equal(ymd(T.timeRange({ preset: '3months' }, now).from), '2025-10-15');
  assert.equal(ymd(T.timeRange({ preset: 'custom', from: { n: 14, unit: 'months' }, to: { n: 1, unit: 'months' } }, now).from), '2024-11-15');
});

test('months clamp to month end', () => {
  assert.equal(ymd(T.ago(new Date(2026, 2, 31, 12), 1, 'months')), '2026-2-28');
  assert.equal(ymd(T.ago(new Date(2024, 2, 31, 12), 1, 'months')), '2024-2-29');
});

test('invalid numbers -> treated as All', () => {
  const bad = [['', 3], [3, ''], ['abc', 3], [-1, 3], [1.5, 3], [null, 3], [3, undefined], [99999, 3]];
  for (const [a, b] of bad) {
    const r = range({ preset: 'custom', from: { n: a, unit: 'months' }, to: { n: b, unit: 'months' } });
    assert.deepEqual(r, { from: null, to: null }, JSON.stringify([a, b]));
  }
  assert.deepEqual(range({ preset: 'custom', from: { n: 1, unit: 'years' }, to: { n: 0, unit: 'days' } }), { from: null, to: null });
  assert.deepEqual(range({ preset: 'custom' }), { from: null, to: null });
});

test('inRange: preset, custom, edges', () => {
  const month = range({ preset: 'month' });
  assert.equal(T.inRange(at(2026, 12, 1), month), true);
  assert.equal(T.inRange(at(2026, 10, 1), month), false);
  const c = range({ preset: 'custom', from: { n: 6, unit: 'months' }, to: { n: 3, unit: 'months' } });
  assert.equal(T.inRange(at(2026, 7, 1), c), true);
  assert.equal(T.inRange(at(2026, 12, 1), c), false);
  assert.equal(T.inRange(at(2026, 1, 1), c), false);
  assert.equal(T.inRange('2026-07-01', c), true);
});

test('unparseable or missing received: kept only under All', () => {
  const all = range({ preset: 'all' }), month = range({ preset: 'month' });
  for (const r of ['', null, undefined, 'not a date']) {
    assert.equal(T.inRange(r, all), true);
    assert.equal(T.inRange(r, month), false);
  }
});

test('storage round trip; bad data -> all', () => {
  const s = { preset: 'custom', from: { n: 6, unit: 'months' }, to: { n: 3, unit: 'months' } };
  assert.deepEqual(T.fromStorage(T.toStorage(s)), s);
  for (const bad of [null, '', 'x', '{}', '[1]']) assert.deepEqual(T.fromStorage(bad), { preset: 'all' });
});

test('index.html wires the time filter (inbox only, labelled controls)', () => {
  const html = fs.readFileSync(path.join(__dirname, '../site/index.html'), 'utf8');
  assert.match(html, /src="time-filter\.js"/);
  assert.match(html, /us_time/);
  assert.match(html, /id="tPreset"/);
  assert.match(html, /aria-label="Time range"/);
});

test('fromStorage: unknown preset falls back to all, known ones pass', () => {
  assert.deepEqual(T.fromStorage('{"preset":"decade"}'), { preset: 'all' });
  assert.deepEqual(T.fromStorage('{"preset":"week"}'), { preset: 'week' });
  assert.deepEqual(T.fromStorage('{"preset":"custom"}'), { preset: 'custom' });
});
