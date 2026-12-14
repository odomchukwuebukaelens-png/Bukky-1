// Why Italy switched sides — maps.
// m1 Mussolini's parallel war, autumn 1940 (Egypt, East Africa, Greece); m2 Italy in July 1943, surrounded;
// m3 the flight of the King and Badoglio, 9 September 1943; m4 Italy split in two, 1943–1945.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { ROM: [12.5, 41.9], PES: [14.21, 42.46], ORT: [14.40, 42.35], BRI: [17.94, 40.63], SAL: [14.77, 40.68],
              NAP: [14.25, 40.85], CAS: [13.81, 41.49], GAR: [13.77, 41.22], SALO: [10.52, 45.6], BRE: [11.5, 47.0],
              TRI: [13.18, 32.89], ADD: [38.75, 9.03], TIR: [19.82, 41.33], ATH: [23.73, 37.98], SUE: [32.55, 30.0],
              SID: [25.9, 31.6], TAR: [17.24, 40.47], PAL: [13.36, 38.12], TUN: [10.18, 36.8], MAL: [14.5, 35.9] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a', GREEN = '#2f5d3a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 76, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.15, width: 9, color: '#e04a3a', ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 50, bg: RED, y: 150, ...o });
  const ITALY = ['380'], YUGO = ['705', '191', '070', '688', '499', '807'];
  const GUSTAV = [L.GAR, [13.85, 41.35], L.CAS, [13.95, 41.7], [14.1, 41.95], [14.25, 42.15], L.ORT];
  return [
    // m1 — Mussolini's own war, 1940
    { seg: 'm1', cam: [['start', 23, 27.5, 980], ['october', 19, 38, 1500, 2.2]],
      items: [
        yr('1940'),
        fill(ITALY, GREEN, 'start', 'end+0.5', { alpha: 0.5 }), fill(['434'], GREEN, 'start', 'end+0.5', { alpha: 0.35 }),
        fill(['231', '232', '706'], GREEN, 'start', 'end+0.5', { alpha: 0.35 }), fill(['008'], GREEN, 'start', 'end+0.5', { alpha: 0.45 }),
        mapt('ITALY', [12.8, 43.2], 'start', 'end+0.5', 40), mapt('LIBYA', [17.5, 27.5], 'start', 'end+0.5', 38),
        mapt('ITALIAN EAST AFRICA', [41.5, 9.0], 'start', 'end+0.5', 32),
        co("MUSSOLINI'S EMPIRE", 'start', 'september', { bg: GREEN }),
        fill(['818'], BLUE, 'september', 'end+0.5', { alpha: 0.3 }), mapt('EGYPT', [29.5, 26.5], 'september', 'end+0.5', 34),
        arr([24.8, 31.6], [29.0, 31.0], 'egypt', 'end+0.5', { bend: 0.05 }), lab('SUEZ', [32.9, 30.3], 'suez', 'end+0.5', { color: BLUE }),
        ic('brit_inf', [36.0, 16.0], 'british', 'end+0.5', { size: 64 }),
        fill(['300'], BLUE, 'october', 'end+0.5', { alpha: 0.35 }), mapt('GREECE', [22.2, 39.6], 'october', 'end+0.5', 34),
        arr(L.TIR, [21.0, 39.6], 'albania', 'end+0.5', { bend: 0.1 }),
        co('28 OCTOBER 1940: INVASION OF GREECE', 'greece', 'end+0.5', { bg: RED, size: 44 }),
      ] },
    // m2 — July 1943
    { seg: 'm2', cam: [['start', 13, 40, 1700], ['alps', 12, 43, 1500, 2.0]],
      items: [
        yr('JULY 1943'),
        fill(ITALY, GREEN, 'start', 'end+0.5', { alpha: 0.45 }), mapt('ITALY', [12.8, 43.0], 'start', 'end+0.5', 38),
        fill(['788', '012', '434'], BLUE, 'africa', 'end+0.5', { alpha: 0.35 }), mapt('ALLIED NORTH AFRICA', [7.0, 33.0], 'africa', 'end+0.5', 32),
        arr(L.TUN, [13.8, 37.4], 'sicily', 'end+0.5', { color: '#3a7bd5', bend: 0.1 }), lab('SICILY', [12.0, 37.0], 'sicily', 'end+0.5', { color: BLUE }),
        ic('bomb', [10.5, 44.6], 'bombers', 'end+0.5', { size: 56 }), ic('bomb', [14.3, 41.4], 'bombers', 'end+0.5', { size: 56 }),
        ic('battleship', [9.6, 43.0], 'navy', 'end+0.5', { size: 58 }),
        fill(['276', '040'], RED, 'alps', 'end+0.5', { alpha: 0.45 }), mapt('GERMANY', [11.2, 48.6], 'alps', 'end+0.5', 32),
        arr(L.BRE, [11.2, 45.4], 'passes', 'end+0.5', { bend: 0.05 }),
        co('A BATTLEFIELD EITHER WAY', 'battlefield', 'end+0.5', { bg: RED }),
      ] },
    // m3 — the flight, 9 September 1943
    { seg: 'm3', cam: [['start', 14.6, 41.8, 4200], ['brindisi', 15.8, 41.3, 4000, 2.0]],
      items: [
        yr('9 SEPTEMBER 1943'),
        fill(ITALY, GREEN, 'start', 'end+0.5', { alpha: 0.35 }),
        lab('ROME', [12.0, 42.15], 'start', 'end+0.5', { color: RED }), ic('crown', [12.5, 41.6], 'start', 'end+0.5', { size: 58 }),
        ln([L.ROM, [13.2, 42.1], [13.8, 42.3], L.PES], 'apennines', 'end+0.5', { color: GOLD, width: 6, dur: 2.2 }),
        lab('PESCARA', [14.3, 42.75], 'adriatic', 'end+0.5', { color: GOLD }),
        ln([L.ORT, [15.6, 41.95], [16.9, 41.3], L.BRI], 'corvette', 'end+0.5', { color: GOLD, width: 6, dash: [12, 8], dur: 2.5 }),
        ic('warship', [16.0, 41.8], 'corvette', 'end+0.5', { size: 54 }),
        lab('BRINDISI', [17.6, 40.95], 'brindisi', 'end+0.5', { color: BLUE }),
        co('NO ORDERS FOR ROME', 'orders', 'end+0.5', { bg: RED }),
        ic('ger_ww2', [12.0, 41.75], 'troops', 'end+0.5', { size: 54 }),
      ] },
    // m4 — Italy split in two
    { seg: 'm4', cam: [['start', 12.8, 42.2, 3000]],
      items: [
        yr('1943–1945'),
        fill(ITALY, GREY, 'start', 'end+0.5', { alpha: 0.35 }),
        lab('SALERNO', [15.0, 40.45], 'salerno', 'end+0.5', { color: BLUE }), lab('NAPLES', [13.4, 40.6], 'naples', 'end+0.5', { color: BLUE }),
        ic('brit_inf', [15.6, 40.4], 'salerno', 'end+0.5', { size: 56 }),
        ln(GUSTAV, 'line', 'end+0.5', { color: '#e04a3a', width: 8, dur: 2.0 }),
        ic('church', [13.3, 41.55], 'cassino', 'end+0.5', { size: 54 }), lab('MONTE CASSINO', [12.0, 41.35], 'cassino', 'end+0.5', { color: RED }),
        mapt('GERMAN-OCCUPIED · SALÒ REPUBLIC', [11.0, 44.8], 'rome', 'end+0.5', 28),
        mapt("THE KING'S ITALY", [16.0, 39.8], 'rome', 'end+0.5', 28),
        co('TWENTY MONTHS OF WAR, SOUTH TO NORTH', 'twenty', 'end+0.5', { bg: RED, size: 44 }),
      ] },
  ];
};
