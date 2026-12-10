// Switzerland and the victims' money — two maps: Switzerland encircled (June 1940); gold → francs → raw materials.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { BER: [13.4, 52.52], BERN: [7.45, 46.95], LIS: [-9.14, 38.72], MAD: [-3.7, 40.42], BUC: [26.1, 44.43] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  return [
    // m1 — June 1940: Switzerland surrounded by the Axis and occupied France
    { seg: 'm1', cam: [['start', 7, 48, 1700], ['surrounded', 8.2, 46.8, 2300, 2.4], ['needs', 8.5, 48.2, 1900, 2.2]],
      items: [
        yr('JUNE 1940'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.7 }),
        fill(['276', '040'], RED, 'start', 'end+0.5', { alpha: 0.55 }),
        fill(['380'], RED, 'surrounded', 'end+0.5', { alpha: 0.4 }),
        fill(['250'], GREY, 'france', 'end+0.5', { alpha: 0.5 }),
        mapt('GERMANY', [10.5, 50.8], 'start', 'end+0.5', 40), mapt('FRANCE', [2.5, 46.8], 'france', 'end+0.5', 40),
        mapt('ITALY', [11.2, 44.4], 'surrounded', 'end+0.5', 40), lab('SWITZERLAND', [8.2, 46.75], 'start', 'end+0.5', { color: GOLD }),
        lab('BERN', [7.45, 47.15], 'surrounded', 'end+0.5'),
        ic('ger_ww2', [9.6, 48.6], 'surrounded', 'end+0.5', { size: 76 }),
        co('SURROUNDED ON EVERY SIDE', 'surrounded', 'needs'),
        co('COAL · GRAIN · RAW MATERIALS', 'depends', 'end+0.5', { bg: GOLD }),
      ] },
    // m2 — gold Berlin → Bern; francs → Lisbon, Madrid, Bucharest; tungsten and oil → Germany
    { seg: 'm2', cam: [['start', 9, 49.5, 1900], ['francs', 6, 45.5, 1150, 2.6]],
      items: [
        yr('1940–1945'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.7 }), fill(['276', '040'], RED, 'start', 'end+0.5', { alpha: 0.5 }),
        lab('BERLIN', [13.4, 52.95], 'start', 'end+0.5'), lab('BERN', [7.45, 47.3], 'start', 'end+0.5'),
        ln([L.BER, [10.5, 50], L.BERN], 'gold', 'end+0.5', { color: '#e8c547', width: 8, dash: [16, 8], dur: 2.5 }),
        ic('coins', [8.9, 48.6], 'gold', 'end+0.5', { size: 80 }),
        lab('LISBON', [-9.6, 37.6], 'francs', 'end+0.5'), lab('MADRID', [-2.6, 41.3], 'francs', 'end+0.5'), lab('BUCHAREST', [26.1, 44.9], 'francs', 'end+0.5'),
        ln([L.BERN, [0, 42.5], L.LIS], 'francs', 'end+0.5', { color: '#fff', width: 6, dash: [12, 8], dur: 2.5 }),
        ln([L.BERN, [1.5, 43.6], L.MAD], 'francs', 'end+0.5', { color: '#fff', width: 6, dash: [12, 8], dur: 2.5 }),
        ln([L.BERN, [16.5, 45.2], L.BUC], 'francs', 'end+0.5', { color: '#fff', width: 6, dash: [12, 8], dur: 2.5 }),
        co('GOLD → FRANCS', 'francs', 'there', { bg: GOLD }),
        ln([L.LIS, [-4, 46], [5, 50.5], L.BER], 'there', 'end+0.5', { color: '#c0392b', width: 7, dash: [16, 8], dur: 3 }),
        ln([L.BUC, [20, 49], L.BER], 'there', 'end+0.5', { color: '#c0392b', width: 7, dash: [16, 8], dur: 3 }),
        ic('bomb', [-8.6, 41.4], 'there', 'end+0.5', { size: 70 }), lab('TUNGSTEN', [-8.6, 43.0], 'there', 'end+0.5', { color: RED }),
        ic('oil_barrel', [26.1, 46.0], 'there', 'end+0.5', { size: 70 }), lab('OIL', [26.1, 47.3], 'there', 'end+0.5', { color: RED }),
      ] },
  ];
};
