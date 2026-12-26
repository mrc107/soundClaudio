// Inbox page (site/index.html) accessibility: key handling, the shortcuts setting, the "O" safety, contrast, and markup checks.
// Issues: mrc107/trackClaudio#18 and #19.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const K = require('../site/inbox-keys.js');

const html = fs.readFileSync(path.join(__dirname, '../site/index.html'), 'utf8');
const ev = (key, target = {}, extra = {}) => K.keyAction({ key, target, mode: 'inbox', shortcutsOn: true, ...extra });
const BUTTON = { tag: 'BUTTON' }, LINK = { tag: 'A' }, SLIDER = { tag: 'INPUT', type: 'range' }, SEARCH = { tag: 'INPUT', type: 'search' };
const CARD = { tag: 'ARTICLE', isCard: true }, TRACK = { tag: 'DIV', isTrack: true }, PAGE = { tag: 'BODY' };

test('Enter and Space on buttons, links and track rows are left to the browser', () => {
  for (const t of [BUTTON, LINK, TRACK, { tag: 'INPUT', type: 'checkbox' }, { tag: 'SUMMARY' }]) {
    assert.equal(ev('Enter', t), null, 'Enter on ' + t.tag);
    assert.equal(ev(' ', t), null, 'Space on ' + t.tag);
  }
});

test('a focused slider keeps its arrows, Home/End/PageUp/PageDown, Enter and Space', () => {
  for (const k of [...K.SLIDER_KEYS, 'Enter', ' ']) assert.equal(ev(k, SLIDER), null, k);
  assert.equal(ev('j', SLIDER), 'next-card', 'letters still work from a slider');
});

test('typing in the search box or any text field is never a shortcut', () => {
  for (const t of [SEARCH, { tag: 'INPUT', type: 'text' }, { tag: 'INPUT' }, { tag: 'TEXTAREA' }, { tag: 'DIV', editable: true }])
    for (const k of ['o', 'Enter', ' ', 'ArrowLeft']) assert.equal(ev(k, t), null, k + ' in ' + t.tag);
});

test('page and card shortcuts map as before', () => {
  assert.equal(ev('Enter', CARD), 'open');
  assert.equal(ev('Enter', PAGE), 'open');
  assert.equal(ev(' ', PAGE), 'play');
  assert.equal(ev(' ', CARD), 'play');
  assert.equal(ev('ArrowLeft', PAGE), 'seek-back');
  assert.equal(ev('ArrowDown', BUTTON), 'next-track', 'arrows on a button are not native, shortcut kept');
  assert.equal(ev('O', PAGE), 'order');
  assert.equal(ev('x', PAGE), 'skip');
  assert.equal(ev('=', PAGE), 'pitch-up');
  assert.equal(ev('q', PAGE), null);
});

test('shortcuts off: only Enter-to-open stays, every one-key shortcut is off', () => {
  const off = { shortcutsOn: false };
  for (const k of ['j', 'k', 'o', 'w', 's', 'x', 'u', ' ', 'ArrowLeft', 'ArrowUp', '+', '-', '0'])
    assert.equal(ev(k, PAGE, off), null, k);
  assert.equal(ev('Enter', CARD, off), 'open');
});

test('modifiers and other views are ignored', () => {
  assert.equal(ev('o', PAGE, { meta: true }), null);
  assert.equal(ev('o', PAGE, { ctrl: true }), null);
  assert.equal(ev('o', PAGE, { alt: true }), null);
  assert.equal(ev('o', PAGE, { mode: 'tracker' }), null);
});

test('keys in the player, or with another page over the inbox, only ever drive the player', () => {
  const DECK = { tag: 'BUTTON', inDeck: true };
  for (const k of ['o', 'w', 's', 'x', 'u', 'j', 'k', 'Enter']) {
    assert.equal(ev(k, DECK), null, k + ' in the player');
    assert.equal(ev(k, PAGE, { covered: true }), null, k + ' while covered');
  }
  assert.equal(ev('ArrowLeft', DECK), 'seek-back');
  assert.equal(ev(' ', PAGE, { covered: true }), 'play');
});

test('shortcuts setting round-trips through localStorage; default is on', () => {
  assert.equal(K.shortcutsFromStorage(null), true);
  assert.equal(K.shortcutsFromStorage(K.shortcutsToStorage(false)), false);
  assert.equal(K.shortcutsFromStorage(K.shortcutsToStorage(true)), true);
});

test('"O" with Send directly on asks again for email orders; drafts and web shops do not', () => {
  assert.equal(K.orderNeedsConfirm(true, 'email'), true);
  assert.equal(K.orderNeedsConfirm(true, undefined), true);
  assert.equal(K.orderNeedsConfirm(true, 'web'), false);
  assert.equal(K.orderNeedsConfirm(false, 'email'), false);
  assert.match(html, /K\.orderNeedsConfirm\(sendOrders, c\.orderVia\) && !confirmBox\(/, 'the keyboard order path uses the guard');
});

test('contrast: Undo link and dimmed cards reach 4.5:1', () => {
  assert.ok(Math.abs(K.contrast('#000000', '#ffffff') - 21) < 1e-9);
  assert.ok(K.contrast('#ff6a1a', '#f1ebe2') < 2.5, 'the old Undo colour really failed');
  const tokens = fs.readFileSync(path.join(__dirname, '../site/sound.css'), 'utf8');      // the colours live in the shared tokens file
  const undo = tokens.match(/--acc-on-ink:\s*(#[0-9a-fA-F]{6})/)[1], ink = tokens.match(/--ink:\s*(#[0-9a-fA-F]{6})/)[1];
  assert.ok(K.contrast(undo, ink) >= 4.5, 'Undo ' + K.contrast(undo, ink).toFixed(2));
  const bg = tokens.match(/--paper:\s*(#[0-9a-fA-F]{6})/)[1], mute = tokens.match(/--ink-2:\s*(#[0-9a-fA-F]{6})/)[1];
  assert.ok(K.contrast(mute, bg) >= 4.5, 'dimmed card text ' + K.contrast(mute, bg).toFixed(2));
  assert.doesNotMatch(html, /\.card\.done\{opacity/, 'dimmed cards no longer fade their text with opacity');
});

test('markup: focus ring, focusable tracks, iframe title, aria-expanded, full titles, undo, toggle, lang, deck padding', () => {
  assert.match(html, /:focus-visible\{outline:2px solid/);
  assert.doesNotMatch(html, /\.card\{[^}]*outline:none/);
  assert.match(html, /class="trk" data-t="\$\{j\}" tabindex="0" role="button"/);
  assert.match(html, /<iframe title="/);
  assert.match(html, /aria-expanded="false" aria-controls="d\$\{i\}"/);
  assert.match(html, /setAttribute\('aria-expanded', 'true'\)/);
  assert.match(html, /title="\$\{esc\(c\.title\)\} \(open/);
  assert.match(html, /id="undoLast" hidden/);
  assert.match(html, /id="shortcuts" aria-pressed="true"/);
  assert.match(html, /localStorage\.setItem\('us_shortcuts'/);
  assert.match(html, /<html lang="en">/);
  assert.doesNotMatch(html, /Cerco le preview/);
  assert.doesNotMatch(html, /<span class="mini" aria-pressed/, 'a lone source label is not a toggle');
  assert.match(html, /padding-bottom:calc\(var\(--deck-h\)/);
  assert.match(html, /bottom:calc\(var\(--deck-h\) \+ 12px\)/);
  assert.match(html, /<script src="inbox-keys\.js"><\/script>/);
});

test('inbox: time range recomputed at each render, time-filter empty message, count follows filter', () => {
  const h = require('node:fs').readFileSync(require('node:path').join(__dirname, '../site/index.html'), 'utf8');
  assert.match(h, /function tcards\(\) \{ setTime\(\);/);
  assert.match(h, /Nothing in this time range — choose a wider range/);
  assert.match(h, /inTime\.filter\(c => c\.status === 'open'\)/);
});

// ---- Phone layout (iOS plan, task 2). Written first: these fail until tasks 3 and 5 are built. ----
test('phone: Order / Wishlist / Skip buttons are at least 44px tall under 720px', () => {
  const m = html.match(/@media\(max-width:720px\)\{([^@]*?)\n\}/g) || [];
  const phone = m.join('\n');
  const h = phone.match(/\.acts \.btn\{[^}]*min-height:(\d+)px/);
  assert.ok(h, 'phone block must set min-height on .acts .btn');
  assert.ok(Number(h[1]) >= 44, 'min-height ' + h[1] + 'px is below 44px');
});

test('phone: page covers the notch area and can be added to the home screen', () => {
  assert.match(html, /<meta name="viewport"[^>]*viewport-fit=cover/);
  assert.match(html, /rel="manifest"/);
  assert.match(html, /apple-mobile-web-app-capable/);
});

test('phone: "Send directly" is never on for a touch device, whatever the server says', () => {
  assert.equal(K.sendOnDevice(true, true), false, 'touch + server on');
  assert.equal(K.sendOnDevice(true, false), true, 'desktop keeps the server setting');
  assert.equal(K.sendOnDevice(false, true), false);
  assert.equal(K.sendOnDevice(false, false), false);
});

// ---- Swipe gestures (iOS plan, task 4). Horizontal only: vertical drags stay page scrolling. Right = order, left = skip. ----
test('swipeAction: long, mostly horizontal drags only', () => {
  assert.equal(K.swipeAction({ dx: 120, dy: 6 }), 'order');
  assert.equal(K.swipeAction({ dx: -120, dy: -10 }), 'skip');
  assert.equal(K.swipeAction({ dx: 60, dy: 0 }), null, 'too short');
  assert.equal(K.swipeAction({ dx: 100, dy: 80 }), null, 'diagonal is a scroll, not a swipe');
  assert.equal(K.swipeAction({ dx: 5, dy: -200 }), null, 'vertical never acts');
  assert.equal(K.swipeAction({ dx: 0, dy: 0 }), null);
});

test('swipeStartOk: not from buttons, links, sliders, text fields or the opened detail', () => {
  assert.equal(K.swipeStartOk({ tag: 'ARTICLE', isCard: true }), true);
  assert.equal(K.swipeStartOk({ tag: 'DIV' }), true);
  for (const t of [{ tag: 'BUTTON' }, { tag: 'A' }, { tag: 'INPUT', type: 'range' }, { tag: 'INPUT', type: 'search' }, { tag: 'DIV', inDetail: true }, { tag: 'IFRAME' }])
    assert.equal(K.swipeStartOk(t), false, t.tag);
});

test('markup: cards allow vertical scroll only, and the list uses the swipe helpers', () => {
  assert.match(html, /\.card\{[^}]*touch-action:pan-y pinch-zoom/, 'vertical scroll and pinch-zoom stay');
  assert.match(html, /K\.swipeAction\(/);
  assert.match(html, /K\.swipeStartOk\(/);
  assert.match(html, /!e\.isPrimary \|\| sw/, 'a second finger never starts or replaces a swipe');
  assert.match(html, /orderVia === 'web'\) \{ toast\(/, 'a swipe never opens a web shop');
  assert.match(html, /pointerType !== 'touch'/, 'swipes are for touch only; a mouse drag never acts');
});
