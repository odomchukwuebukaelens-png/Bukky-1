// Why Russia hasn't nuked Ukraine — maps.
// m1 Ukraine's inherited arsenal (1991): silos, bomber bases, codes in Moscow; m2 Kherson on the west bank (autumn 2022).
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { PERV: [30.85, 48.05], KHM: [27.0, 49.42], PRY: [32.39, 50.59], UZY: [30.41, 49.82], KYIV: [30.52, 50.45],
              MOS: [37.62, 55.75], KHE: [32.62, 46.64], KAKH: [33.37, 46.78], ANT: [32.72, 46.67] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 92, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: o.rects ? 'region' : 'fill', ids, color, at, until, ...o });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.12, width: 9, color: '#e04a3a', ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 46, bg: RED, y: 150, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const boom = (ll, times, until, o = {}) => ({ type: 'boom', ll, at: times[0], times, until, r: 40, ...o });
  const UA = ['804'], RU = ['643'];
  const DNIPRO = [[35.0, 47.75], [34.4, 47.5], [33.9, 47.2], [33.55, 46.95], [33.37, 46.78], [33.05, 46.72], [32.72, 46.67], [32.62, 46.62], [32.3, 46.55], [31.95, 46.58]];
  return [
    // m1 — what Ukraine inherited in 1991
    { seg: 'm1', cam: [['start', 31.4, 48.6, 3000], ['pervomaisk', 29.3, 48.8, 4600, 2.2], ['bombers', 31.3, 50.1, 4600, 2.2], ['moscow', 34.0, 52.4, 1500, 2.6]],
      items: [
        yr('1991'),
        fill(UA, GOLD, 'start', 'end+0.5', { alpha: 0.4 }), fill(RU, GOLD, 'start', 'end+0.5', { alpha: 0.4, rects: [[32.4, 44.3, 36.55, 46.25]] }), mapt('UKRAINE', [31.6, 48.4], 'start', 'moscow', 46),
        lab('KYIV', L.KYIV, 'start', 'end+0.5', { color: BLUE }),
        ic('icbm', L.PERV, 'pervomaisk', 'end+0.5'), lab('PERVOMAISK', [30.85, 47.75], 'pervomaisk', 'end+0.5', { color: RED }),
        ic('icbm', L.KHM, 'khmelnytskyi', 'end+0.5'), lab('KHMELNYTSKYI', [27.0, 49.12], 'khmelnytskyi', 'end+0.5', { color: RED }),
        ic('bomb', L.PRY, 'pryluky', 'end+0.5', { size: 80 }), lab('PRYLUKY', [32.39, 50.3], 'pryluky', 'end+0.5', { color: RED }),
        ic('bomb', L.UZY, 'uzyn', 'end+0.5', { size: 80 }), lab('UZYN', [30.1, 49.62], 'uzyn', 'end+0.5', { color: RED }),
        co('THE THIRD-LARGEST NUCLEAR ARSENAL ON EARTH', 'start', 'codes', { bg: RED, size: 40 }),
        fill(RU, RED, 'moscow', 'end+0.5', { alpha: 0.3, rects: [[19, 46.25, 180, 82], [36.55, 41, 180, 46.25]] }), fill(RU, GOLD, 'moscow', 'end+0.5', { alpha: 0.4, rects: [[32.4, 44.3, 36.55, 46.25]] }),
        ic('kremlin', L.MOS, 'moscow', 'end+0.5', { size: 80 }), lab('MOSCOW', [37.62, 55.35], 'moscow', 'end+0.5', { color: RED }),
        arr(L.MOS, [31.8, 49.6], 'moscow', 'end+0.5', { color: '#e04a3a', dash: [12, 8], bend: 0.1 }),
        co('THE LAUNCH CODES STAYED IN MOSCOW', 'moscow', 'end+0.5', { bg: RED, size: 40 }),
      ] },
    // m2 — Kherson, autumn 2022
    { seg: 'm2', cam: [['start', 33.2, 47.0, 5200], ['bank', 32.75, 46.8, 15000, 2.4], ['bridges', 32.95, 46.72, 19000, 2.2], ['collapsed', 32.85, 46.72, 16000, 2.4]],
      items: [
        yr('AUTUMN 2022'),
        lab('KHERSON', [32.45, 46.66], 'kherson', 'end+0.5', { color: RED }),
        ln(DNIPRO, 'dnipro', 'end+0.5', { color: '#3a7bd5', width: 10, dur: 2.0 }),
        mapt('DNIPRO', [33.1, 46.62], 'dnipro', 'end+0.5', 26),
        mapt('WEST BANK', [32.55, 46.95], 'bank', 'end+0.5', 30),
        arr([33.75, 46.35], [33.2, 46.62], 'supply', 'end+0.5', { color: '#e04a3a', bend: 0.08 }),
        arr([33.55, 46.25], [32.85, 46.58], 'supply', 'end+0.5', { color: '#e04a3a', bend: 0.08 }),
        mapt('RUSSIAN SUPPLY LINES', [33.6, 46.18], 'supply', 'end+0.5', 22),
        boom(L.ANT, ['bridges', 'bridges+0.5'], 'end+0.5'), lab('ANTONIVSKYI BRIDGE', [32.85, 46.55], 'bridges', 'end+0.5', { color: RED }),
        boom(L.KAKH, ['again', 'again+0.4'], 'end+0.5'), lab('NOVA KAKHOVKA', [33.42, 46.86], 'again', 'end+0.5', { color: RED }),
        co('AN ARMY WITH ITS BACK TO THE WATER', 'trapped', 'end+0.5', { bg: RED, size: 42 }),
      ] },
  ];
};
