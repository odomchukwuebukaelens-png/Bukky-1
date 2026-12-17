// Why America hasn't invaded Iran — maps.
// m1 Iran's natural walls: Zagros, Alborz, the salt deserts, the Strait of Hormuz.
// m2 The Strait of Hormuz: ~33 km at its narrowest, Iran on one side, Oman on the other, a fifth of the world's oil.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { THR: [51.39, 35.69], BAG: [44.37, 33.31], HOR: [56.35, 26.55], KHARG: [50.32, 29.24], BAND: [56.27, 27.18], MUS: [56.25, 26.2], QESHM: [55.9, 26.8] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', BROWN = '#8a5a2b', SAND = '#d8b26a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const glow = (ids, at, until) => ({ type: 'glow', ids, at, until });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 78, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 46, bg: RED, y: 150, ...o });
  const IRN = ['364'], IRQ = ['368'], OMN = ['512'];
  const ZAGROS = [[45.4, 35.9], [46.6, 34.4], [48.0, 33.0], [49.6, 31.4], [51.4, 29.9], [53.4, 28.6], [55.8, 27.7]];
  const ALBORZ = [[48.4, 37.4], [49.8, 36.7], [51.2, 36.1], [52.8, 36.0], [54.4, 36.4], [56.2, 37.2]];
  return [
    { seg: 'm1', cam: [['start', 51.5, 32.5, 2600], ['zagros', 48.8, 32.5, 3400, 2.4], ['alborz', 52.2, 35.8, 3600, 2.4], ['middle', 56.0, 32.8, 3000, 2.4], ['south', 56.0, 27.2, 4600, 2.6]],
      items: [
        fill(IRN, RED, 'start', 'end+0.5', { alpha: 0.3 }),
        mapt('IRAN', [54.5, 33.2], 'start', 'west', 52),
        lab('TEHRAN', L.THR, 'start', 'end+0.5', { color: BLUE }),
        fill(IRQ, '#5a5a5a', 'iraq', 'north', { alpha: 0.35 }), mapt('IRAQ', [43.5, 33.0], 'iraq', 'north', 40),
        ln(ZAGROS, 'zagros', 'end+0.5', { color: BROWN, width: 14, dur: 2.2, label: 'ZAGROS MOUNTAINS' }),
        ln(ALBORZ, 'alborz', 'end+0.5', { color: BROWN, width: 14, dur: 2.0, label: 'ALBORZ' }),
        co('PEAKS HIGHER THAN THE ALPS', 'peaks', 'middle', { bg: BROWN, size: 40 }),
        mapt('DASHT-E KAVIR', [54.6, 34.6], 'deserts', 'end+0.5', 34),
        mapt('DASHT-E LUT', [58.6, 31.0], 'deserts', 'end+0.5', 34),
        co('TWO GREAT SALT DESERTS', 'deserts', 'south', { bg: GOLD, size: 40 }),
        lab('STRAIT OF HORMUZ', L.HOR, 'hormuz', 'end+0.5', { color: RED }),
        co('THE GATE TO THE OPEN SEA', 'gate', 'end+0.5', { bg: BLUE, size: 40 }),
      ] },
    { seg: 'm2', cam: [['start', 54.5, 27.0, 4200], ['narrowest', 56.4, 26.6, 9000, 2.6], ['iran\'s', 56.1, 26.8, 7500, 2.2], ['oil', 55.5, 26.6, 5000, 2.6]],
      items: [
        fill(IRN, RED, 'start', 'end+0.5', { alpha: 0.3 }), mapt('IRAN', [56.5, 28.3], 'start', 'end+0.5', 44),
        yr('2026'),
        ln([[56.28, 26.95], [56.45, 26.5]], 'kilometres', 'end+0.5', { color: '#ffd23f', width: 6, dash: [10, 6], dur: 1.2, label: '≈ 33 KM' }),
        co('ABOUT 33 KM AT ITS NARROWEST', 'kilometres', 'oman', { bg: RED, size: 40 }),
        lab('BANDAR ABBAS', L.BAND, 'iran\'s', 'end+0.5', { color: RED }), lab('QESHM', L.QESHM, 'islands', 'end+0.5', { color: RED }),
        fill(OMN, BLUE, 'oman', 'end+0.5', { alpha: 0.35 }), lab('OMAN', L.MUS, 'oman', 'end+0.5', { color: BLUE }),
        ic('oil_barrel', [55.3, 26.3], 'oil', 'end+0.5', { size: 90 }),
        co('ABOUT A FIFTH OF THE WORLD\'S OIL', 'fifth', 'end+0.5', { bg: GOLD, size: 40 }),
      ] },
  ];
};
