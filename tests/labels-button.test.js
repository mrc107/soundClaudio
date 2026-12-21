// Issue trackClaudio#25: the Labels button must send the CURRENTLY ticked release ids every time it is pressed.
// Loads makeLabels() from site/arrivals.html and runs it against a stubbed window, changing `rows` between clicks.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'site', 'arrivals.html'), 'utf8');
const m = html.match(/function makeLabels\(\) \{[\s\S]*?\n\}\n/);
assert.ok(m, 'makeLabels() not found in site/arrivals.html');

function setup() {
  const opened = [], said = [];
  const ctx = { LABELS: 'http://127.0.0.1:8766', rows: [], say: t => said.push(t), window: { open: u => { opened.push(u); return {}; } }, String };
  vm.createContext(ctx);
  vm.runInContext(m[0], ctx);
  return { ctx, opened, said };
}

test('makeLabels sends the current ticks, not a cached selection', () => {
  const { ctx, opened } = setup();
  ctx.rows = [{ include: true, discogs_id: '111' }, { include: true, discogs_id: '222' }, { include: false, discogs_id: '333' }];
  ctx.makeLabels();
  ctx.rows[0].include = false; ctx.rows[2].include = true;          // user changes the ticks
  ctx.makeLabels();
  ctx.rows[1].discogs_id = '999';                                      // ... or picks another release
  ctx.makeLabels();
  assert.deepEqual(opened, [
    'http://127.0.0.1:8766/make?ids=111,222',
    'http://127.0.0.1:8766/make?ids=222,333',
    'http://127.0.0.1:8766/make?ids=999,333',
  ]);
});

test('makeLabels with nothing usable ticked opens nothing', () => {
  const { ctx, opened, said } = setup();
  ctx.rows = [{ include: true, discogs_id: '' }, { include: false, discogs_id: '5' }];
  ctx.makeLabels();
  assert.equal(opened.length, 0);
  assert.equal(said.length, 1);
});
