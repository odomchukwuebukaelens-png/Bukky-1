// Why Germany never invaded the Netherlands in WWI — maps.
// m1 Schlieffen's plan through Dutch Limburg (1905) and Moltke's change; m2 October 1914, Antwerp and the flight north;
// m3 May 1940, the invasion that came after all.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { MAA: [5.69, 50.85], LIE: [5.57, 50.63], ANT: [4.40, 51.22], ROT: [4.48, 51.92], HAG: [4.30, 52.08],
              AMS: [4.90, 52.37], AAC: [6.08, 50.78], BRU: [4.35, 50.85] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a', ORANGE = '#c2691d';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 76, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.12, width: 9, color: '#e04a3a', ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 50, bg: RED, y: 150, ...o });
  const NL = ['528'], BE = ['056'], DE = ['276'], LU = ['442'], FR = ['250'];
  return [
    // m1 — the Schlieffen plan of 1905 and the Dutch strip
    { seg: 'm1', cam: [['start', 5.8, 51.3, 9000], ['limburg', 5.9, 51.0, 15000, 2.0], ['successor', 5.6, 51.2, 9500, 2.0]],
      items: [
        yr('1905'),
        fill(DE, RED, 'germany', 'end+0.5', { alpha: 0.35 }), mapt('GERMANY', [8.3, 51.4], 'germany', 'end+0.5', 40),
        fill(BE, GREY, 'belgium', 'end+0.5', { alpha: 0.35 }), mapt('BELGIUM', [4.5, 50.55], 'belgium', 'end+0.5', 36),
        fill(NL, ORANGE, 'netherlands', 'end+0.5', { alpha: 0.5 }), mapt('NETHERLANDS', [5.5, 52.5], 'netherlands', 'end+0.5', 36),
        mapt('LIMBURG', [6.15, 51.25], 'limburg', 'end+0.5', 28),
        lab('MAASTRICHT', [5.69, 50.85], 'maastricht', 'end+0.5', { color: ORANGE }),
        arr([7.4, 51.45], [5.0, 50.95], 'marched', 'end+0.5', { bend: 0.06 }),
        arr([7.0, 50.65], [4.7, 50.35], 'marched', 'end+0.5', { bend: 0.06 }),
        ic('ger_ww1', [7.6, 51.0], 'marched', 'end+0.5', { size: 64 }),
        co("SCHLIEFFEN'S PLAN, 1905", 'start', 'successor', { bg: RED }),
        co('1911: THE NETHERLANDS TAKEN OUT', 'changed', 'end+0.5', { bg: BLUE, size: 44 }),
      ] },
    // m2 — October 1914, Antwerp
    { seg: 'm2', cam: [['start', 4.8, 51.1, 9000], ['antwerp', 4.5, 51.35, 16000, 2.0]],
      items: [
        yr('OCTOBER 1914'),
        fill(NL, ORANGE, 'start', 'end+0.5', { alpha: 0.45 }), mapt('NETHERLANDS · NEUTRAL', [5.6, 52.2], 'start', 'end+0.5', 32),
        fill(BE, RED, 'occupied', 'end+0.5', { alpha: 0.4 }), mapt('OCCUPIED BELGIUM', [4.6, 50.45], 'occupied', 'end+0.5', 34),
        lab('ANTWERP', L.ANT, 'antwerp', 'end+0.5', { color: RED }),
        mapt('SCHELDT', [4.0, 51.42], 'scheldt', 'end+0.5', 24),
        ic('cannon', [4.65, 51.0], 'guns', 'end+0.5', { size: 60 }),
        arr(L.ANT, [4.55, 51.62], 'north', 'end+0.5', { color: '#3a7bd5', bend: 0.05 }),
        arr([4.5, 51.25], [5.15, 51.62], 'north', 'end+0.5', { color: '#3a7bd5', bend: 0.08 }),
        arr([4.3, 51.25], [3.85, 51.4], 'north', 'end+0.5', { color: '#3a7bd5', bend: 0.08 }),
        co('10 OCTOBER 1914: ANTWERP FALLS', 'fell', 'end+0.5', { bg: RED, size: 44 }),
      ] },
    // m3 — May 1940
    { seg: 'm3', cam: [['start', 5.5, 51.9, 8500], ['paratroopers', 4.6, 52.0, 15000, 2.0], ['east', 5.6, 52.0, 9000, 2.0]],
      items: [
        yr('MAY 1940'),
        fill(DE, RED, 'start', 'end+0.5', { alpha: 0.35 }), mapt('GERMANY', [8.3, 51.6], 'start', 'end+0.5', 38),
        fill(NL, ORANGE, 'start', 'end+0.5', { alpha: 0.45 }), mapt('NETHERLANDS', [5.6, 52.75], 'start', 'end+0.5', 34),
        fill(BE, GREY, 'start', 'end+0.5', { alpha: 0.35 }),
        arr([7.2, 52.25], [5.9, 52.1], 'plan', 'end+0.5', { bend: 0.05 }),
        arr([6.8, 51.55], [5.4, 51.65], 'plan', 'end+0.5', { bend: 0.05 }),
        arr([6.4, 50.75], [4.9, 50.7], 'plan', 'end+0.5', { bend: 0.05 }),
        ic('c47', [4.48, 51.92], 'paratroopers', 'end+0.5', { size: 56 }), ic('c47', [4.32, 52.1], 'paratroopers', 'end+0.5', { size: 56 }),
        lab('ROTTERDAM', [4.48, 51.86], 'rotterdam', 'end+0.5', { color: RED }),
        lab('THE HAGUE', [4.18, 52.16], 'hague', 'end+0.5', { color: RED }),
        ic('ger_ww2', [6.6, 52.0], 'armoured', 'end+0.5', { size: 60 }),
        co('THE WATER LINE COULD NOT STOP AIRCRAFT', 'water', 'end+0.5', { bg: RED, size: 40 }),
      ] },
  ];
};
