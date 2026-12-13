// Why Hitler never invaded Switzerland — six maps.
// m1 spring 1938 (Anschluss), m1b June 1940 (encircled), m2 Tannenbaum, m3 Réduit, m4 coal transit, m5 gold → francs, m6 November 1942.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { BER: [13.4, 52.52], BERN: [7.45, 46.95], LIS: [-9.14, 38.72], MAD: [-3.7, 40.42], BUC: [26.1, 44.43], ANK: [32.85, 39.93],
              ZUR: [8.54, 47.37], BAS: [7.59, 47.56], GEN: [6.14, 46.2], LUC: [8.31, 47.05], MIL: [9.19, 45.46] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const reg = (ids, poly, color, at, until, alpha = 0.6) => ({ type: 'region', ids, poly, color, alpha, at, until });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.15, width: 9, color: '#e04a3a', ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  // German-occupied France, June 1940 – Nov 1942: everything north/west of the demarcation line
  const DEMARC = [[6.05, 46.25], [5.49, 47.09], [4.85, 46.78], [3.33, 46.56], [2.07, 47.22], [1.0, 47.13], [0.15, 45.65], [-0.5, 43.9], [-1.24, 43.16]];
  const OCC = [...DEMARC, [-6, 43.2], [-6, 52], [9, 52], [9, 46.25]];
  const REDUIT = [[6.85, 46.45], [7.3, 46.66], [7.9, 46.86], [8.5, 46.97], [9.0, 47.07], [9.5, 47.08], [9.6, 46.9], [9.4, 46.5], [8.9, 46.33], [8.4, 46.24], [8.0, 46.2], [7.4, 46.14], [7.0, 46.03], [6.82, 46.25]];
  return [
    // m1 — spring 1938: Austria annexed; Germany now wraps around Switzerland
    { seg: 'm1', cam: [['start', 9.5, 47.6, 1500], ['neutrality', 8.2, 46.8, 2400, 2.4]],
      items: [
        yr('SPRING 1938'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.7 }),
        fill(['276'], RED, 'start', 'end+0.5', { alpha: 0.55 }),
        fill(['040'], RED, 'wraps', 'end+0.5', { alpha: 0.55 }),
        fill(['380'], '#5b4a1f', 'mussolini', 'end+0.5', { alpha: 0.5 }),
        fill(['250'], BLUE, 'western', 'end+0.5', { alpha: 0.45 }),
        mapt('GERMANY', [10.5, 50.6], 'start', 'end+0.5', 40), mapt('AUSTRIA', [14.2, 47.6], 'wraps', 'end+0.5', 36),
        mapt('ITALY', [11.2, 44.6], 'mussolini', 'end+0.5', 40), mapt('FRANCE', [3.0, 47.2], 'western', 'end+0.5', 40),
        lab('SWITZERLAND', [8.2, 46.75], 'start', 'end+0.5', { color: GOLD }),
        lab('BASEL', [7.59, 47.75], 'basel', 'end+0.5'),
        ic('ger_ww2', [12.6, 48.0], 'wraps', 'end+0.5', { size: 70 }),
        co('ANSCHLUSS · MARCH 1938', 'wraps', 'mussolini'),
        co('"FULL NEUTRALITY"', 'neutrality', 'end+0.5', { bg: GOLD }),
      ] },
    // m1b — June 1940: Switzerland encircled by Germany, occupied France and Italy
    { seg: 'm1b', cam: [['start', 6.5, 47.0, 1300], ['encircled', 8.2, 46.8, 2300, 2.4], ['depended', 8.0, 47.6, 1500, 2.2]],
      items: [
        yr('JUNE 1940'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.7 }),
        fill(['276', '040'], RED, 'start', 'end+0.5', { alpha: 0.55 }),
        reg(['250'], OCC, RED, 'occupied', 'end+0.5', 0.45),
        fill(['380'], RED, 'italy', 'end+0.5', { alpha: 0.4 }),
        ln(DEMARC, 'gap', 'end+0.5', { color: '#fff', width: 4, dash: [10, 8], dur: 2 }),
        mapt('GERMANY', [10.5, 50.6], 'start', 'end+0.5', 40), mapt('OCCUPIED FRANCE', [1.2, 48.4], 'occupied', 'end+0.5', 34),
        mapt('VICHY', [3.0, 45.0], 'vichy', 'end+0.5', 34), mapt('ITALY', [11.2, 44.6], 'italy', 'end+0.5', 40),
        lab('SWITZERLAND', [8.2, 46.75], 'start', 'end+0.5', { color: GOLD }),
        co('ENCIRCLED BY THE AXIS', 'encircled', 'depended'),
        co('COAL · GRAIN · IRON · OIL', 'coal', 'end+0.5', { bg: GOLD }),
      ] },
    // m2 — Operation Tannenbaum: attacks from north, west and south; division along the Alps
    { seg: 'm2', cam: [['start', 8.2, 47.0, 13000], ['divide', 8.3, 46.8, 14000, 2.4]],
      items: [
        yr('OPERATION TANNENBAUM · 1940'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.55 }),
        fill(['276', '040'], RED, 'start', 'end+0.5', { alpha: 0.5 }),
        reg(['250'], OCC, RED, 'start', 'end+0.5', 0.4),
        fill(['380'], RED, 'italian', 'end+0.5', { alpha: 0.35 }),
        arr([8.5, 48.25], [8.5, 47.45], 'north', 'end+0.5'), arr([7.75, 48.1], [7.62, 47.62], 'north', 'end+0.5'),
        arr([9.6, 47.9], [9.0, 47.35], 'north', 'end+0.5'),
        arr([6.05, 47.45], [7.3, 47.0], 'west', 'end+0.5'), arr([5.75, 46.6], [6.25, 46.3], 'west', 'end+0.5'),
        arr([9.05, 45.65], [8.95, 46.15], 'italian', 'end+0.5', { color: '#d98c2b' }), arr([7.75, 45.85], [7.6, 46.12], 'italian', 'end+0.5', { color: '#d98c2b' }),
        lab('BASEL', [7.59, 47.65], 'basel', 'end+0.5'), lab('ZURICH', [8.54, 47.47], 'zurich', 'end+0.5'),
        lab('BERN', [7.45, 47.05], 'bern', 'end+0.5'), lab('LUCERNE', [8.31, 47.12], 'lucerne', 'end+0.5'), lab('GENEVA', [6.14, 46.12], 'geneva', 'end+0.5'),
        co('≈ 20 DIVISIONS', 'twenty', 'dozen'),
        co('≈ 12 GERMAN DIVISIONS + ITALIANS', 'dozen', 'divide'),
        ln([[6.85, 45.95], [7.6, 46.05], [8.1, 46.35], [8.57, 46.55], [9.3, 46.5], [10.1, 46.6], [10.45, 46.55]], 'divide', 'end+0.5', { color: '#fff', width: 6, dash: [14, 9], dur: 2.5 }),
        mapt('GERMANY', [7.9, 47.25], 'germany#2', 'end+0.5', 34), mapt('ITALY', [8.8, 46.2], 'italy', 'end+0.5', 34),
      ] },
    // m3 — the Réduit: Alpine fortress anchored by Saint-Maurice, Gotthard, Sargans; the plateau outside
    { seg: 'm3', cam: [['start', 8.2, 46.75, 15000], ['outside', 8.0, 46.95, 13500, 2.2]],
      items: [
        yr('THE RÉDUIT · 1940–1944'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.35 }),
        reg(['756'], REDUIT, '#8fd16a', 'block', 'end+0.5', 0.55),
        ln([...REDUIT, REDUIT[0]], 'block', 'end+0.5', { color: '#8fd16a', width: 8, dur: 2.5 }),
        ic('swe_fortress', [7.0, 46.2], 'saint', 'end+0.5', { size: 72 }), lab('SAINT-MAURICE', [7.0, 46.05], 'saint', 'end+0.5'),
        ic('swe_fortress', [9.44, 47.05], 'sargans', 'end+0.5', { size: 72 }), lab('SARGANS', [9.44, 47.2], 'sargans', 'end+0.5'),
        ic('swe_fortress', [8.57, 46.56], 'gotthard', 'end+0.5', { size: 72 }), lab('GOTTHARD', [8.57, 46.42], 'gotthard', 'end+0.5'),
        co('THE NATIONAL REDOUBT', 'block', 'saint'),
        mapt('PLATEAU', [7.6, 47.2], 'outside', 'end+0.5', 38),
        lab('ZURICH', [8.54, 47.42], 'population', 'end+0.5'), lab('BERN', [7.45, 47.0], 'capital', 'end+0.5'),
        lab('BASEL', [7.59, 47.6], 'cities', 'end+0.5'), lab('GENEVA', [6.14, 46.25], 'cities', 'end+0.5'),
        co('CITIES · INDUSTRY · MOST OF THE PEOPLE', 'population', 'army'),
        co('THE ARMY FIGHTS ON FROM THE MOUNTAINS', 'army', 'end+0.5', { bg: '#3d5a3a' }),
      ] },
    // m4 — coal from the Ruhr to Italy through the Gotthard and Simplon; the Brenner as the only alternative
    { seg: 'm4', cam: [['start', 8.6, 48.5, 5200], ['brenner', 9.6, 47.4, 5000, 2.2]],
      items: [
        yr('1940–1944'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.6 }),
        fill(['276', '040'], RED, 'start', 'end+0.5', { alpha: 0.45 }),
        fill(['380'], RED, 'start', 'end+0.5', { alpha: 0.35 }),
        lab('RUHR', [7.1, 51.75], 'start', 'end+0.5'), lab('MILAN', [9.19, 45.3], 'italy', 'end+0.5'),
        ln([[7.0, 51.45], [7.4, 49.5], L.BAS, L.LUC, [8.6, 46.65], [8.95, 46.0], L.MIL], 'coal', 'end+0.5', { color: '#f0a030', width: 10, dur: 3 }),
        ln([L.BAS, L.BERN, [7.99, 46.32], [8.29, 46.12], L.MIL], 'coal', 'end+0.5', { color: '#e8c547', width: 7, dur: 3 }),
        ic('train', [8.6, 46.65], 'coal', 'end+0.5', { size: 110 }),
        lab('GOTTHARD', [8.95, 46.75], 'coal', 'end+0.5', { color: GOLD }), lab('SIMPLON', [7.55, 46.2], 'coal', 'end+0.5', { color: GOLD }),
        co('GERMAN COAL FOR ITALY', 'coal', 'law'),
        co('NO TROOPS, NO WEAPONS — ON PAPER', 'law', 'end+0.5', { bg: GREY }),
        ln([[11.58, 48.14], [11.4, 47.27], [11.5, 47.0], [11.35, 46.5], [10.99, 45.44]], 'brenner', 'end+0.5', { color: '#e04a3a', width: 7, dash: [12, 8], dur: 2 }),
        lab('BRENNER', [12.0, 47.0], 'brenner', 'end+0.5', { color: RED }),
        ic('bomb', [8.6, 46.65], 'tunnels', 'end+0.5', { size: 70 }),
        co('TUNNELS BLOWN = ONLY THE BRENNER', 'tunnels', 'end+0.5'),
      ] },
    // m5 — gold Berlin → Bern; francs → Lisbon, Madrid, Ankara, Bucharest; tungsten, chrome, oil → Germany
    { seg: 'm5', cam: [['start', 9, 49.5, 1900], ['francs', 10, 45.5, 900, 2.6], ['according', 9.5, 49.3, 1700, 2.2]],
      items: [
        yr('1940–1945'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.7 }), fill(['276', '040'], RED, 'start', 'end+0.5', { alpha: 0.5 }),
        lab('BERLIN', [13.4, 52.95], 'start', 'end+0.5'), lab('BERN', [7.45, 47.3], 'start', 'end+0.5'),
        ln([L.BER, [10.5, 50], L.BERN], 'gold', 'end+0.5', { color: '#e8c547', width: 8, dash: [16, 8], dur: 2.5 }),
        ic('coins', [8.9, 48.6], 'gold', 'end+0.5', { size: 80 }),
        lab('LISBON', [-9.6, 37.6], 'lisbon', 'end+0.5'), lab('MADRID', [-2.6, 41.3], 'madrid', 'end+0.5'),
        lab('ANKARA', [32.85, 40.6], 'ankara', 'end+0.5'), lab('BUCHAREST', [26.1, 44.9], 'bucharest', 'end+0.5'),
        ln([L.BERN, [0, 42.5], L.LIS], 'francs', 'end+0.5', { color: '#fff', width: 6, dash: [12, 8], dur: 2.5 }),
        ln([L.BERN, [1.5, 43.6], L.MAD], 'francs', 'end+0.5', { color: '#fff', width: 6, dash: [12, 8], dur: 2.5 }),
        ln([L.BERN, [20, 43], L.ANK], 'francs', 'end+0.5', { color: '#fff', width: 6, dash: [12, 8], dur: 2.5 }),
        ln([L.BERN, [16.5, 45.2], L.BUC], 'francs', 'end+0.5', { color: '#fff', width: 6, dash: [12, 8], dur: 2.5 }),
        co('GOLD → FRANCS', 'francs', 'tungsten', { bg: GOLD }),
        ln([L.LIS, [-4, 46], [5, 50.5], L.BER], 'tungsten', 'end+0.5', { color: '#c0392b', width: 7, dash: [16, 8], dur: 3 }),
        ln([L.ANK, [25, 47], L.BER], 'chrome', 'end+0.5', { color: '#c0392b', width: 7, dash: [16, 8], dur: 3 }),
        ln([L.BUC, [20, 49], L.BER], 'oil', 'end+0.5', { color: '#c0392b', width: 7, dash: [16, 8], dur: 3 }),
        lab('TUNGSTEN', [-8.6, 40.2], 'tungsten', 'end+0.5', { color: RED }), lab('CHROME', [32.85, 38.9], 'chrome', 'end+0.5', { color: RED }),
        ic('oil_barrel', [26.1, 46.0], 'oil', 'end+0.5', { size: 70 }), lab('OIL', [26.1, 47.3], 'oil', 'end+0.5', { color: RED }),
        co('≈ 1.2 BILLION FRANCS IN REICHSBANK GOLD', 'billion', 'fifths', { bg: GOLD }),
        co('≈ 4/5 OF REICHSBANK GOLD SENT ABROAD', 'fifths', 'end+0.5'),
      ] },
    // m6 — November 1942: Germany occupies the rest of France; the ring closes
    { seg: 'm6', cam: [['start', 6.5, 47.0, 1300], ['closed', 8.2, 46.8, 2300, 2.2]],
      items: [
        yr('NOVEMBER 1942'),
        fill(['756'], GOLD, 'start', 'end+0.5', { alpha: 0.7 }),
        fill(['276', '040', '380'], RED, 'start', 'end+0.5', { alpha: 0.5 }),
        reg(['250'], OCC, RED, 'start', 'end+0.5', 0.45),
        fill(['250'], RED, 'occupied', 'end+0.5', { alpha: 0.45 }),
        mapt('GERMAN-OCCUPIED FRANCE', [2.5, 46.4], 'occupied', 'end+0.5', 32),
        lab('SWITZERLAND', [8.2, 46.75], 'start', 'end+0.5', { color: GOLD }),
        co('THE RING CLOSES', 'closed', 'every'),
        co('EVERY BORDER: THE AXIS', 'every', 'end+0.5'),
      ] },
  ];
};
