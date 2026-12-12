// Schindler — one map: Kraków / Płaszów -> Gross-Rosen (men) and Auschwitz (women) -> Brünnlitz, October 1944.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { KRK: [19.94, 50.06], PLA: [19.98, 50.03], AUS: [19.20, 50.03], GRO: [16.28, 50.99], BRU: [16.52, 49.63], ZWI: [16.47, 49.76] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  return [
    { seg: 'm1', cam: [['start', 18.2, 50.2, 6000], ['began', 19.9, 50.05, 32000, 2.2], ['west', 19.55, 50.1, 18000, 2.2], ['northwest', 18.1, 50.4, 11000, 2.4], ['southwest', 18.0, 50.25, 10500, 2.4]],
      items: [
        yr('1944'),
        ic('euro_city', L.KRK, 'began', 'end+0.5', { size: 70 }),
        lab('KRAKÓW', [19.94, 50.2], 'began', 'end+0.5', { color: GOLD }),
        ic('watchtower', L.PLA, 'southern', 'end+0.5', { size: 60 }),
        lab('PŁASZÓW', [20.15, 49.92], 'southern', 'end+0.5', { color: '#e05050' }),
        ic('watchtower', L.AUS, 'west', 'end+0.5', { size: 70 }),
        lab('AUSCHWITZ', [19.2, 49.88], 'west', 'end+0.5', { color: '#e05050' }),
        ln([L.PLA, L.AUS], 'west', 'end+0.5', { color: '#e05050', width: 6, dash: [12, 8], dur: 1.8 }),
        ic('watchtower', L.GRO, 'northwest', 'end+0.5', { size: 70 }),
        lab('GROSS-ROSEN', [16.28, 51.14], 'northwest', 'end+0.5', { color: '#e05050' }),
        ln([L.PLA, [18.2, 50.7], L.GRO], 'northwest', 'end+0.5', { color: '#4a90d9', width: 6, dash: [12, 8], dur: 2.4 }),
        ic('factory', L.BRU, 'southwest', 'end+0.5', { size: 74 }),
        lab('BRÜNNLITZ', [16.9, 49.55], 'southwest', 'end+0.5', { color: GOLD }),
        ln([L.GRO, L.BRU], 'southwest', 'end+0.5', { color: '#4a90d9', width: 6, dash: [12, 8], dur: 2.0 }),
        ln([L.AUS, [18.0, 49.7], L.BRU], 'southwest', 'end+0.5', { color: '#d9a04a', width: 6, dash: [12, 8], dur: 2.4 }),
        lab('ZWITTAU', [16.25, 49.86], 'zwittau', 'end+0.5', { color: BLUE }),
        co('OCTOBER–NOVEMBER 1944 · THE ROAD TO BRÜNNLITZ', 'border', 'end+0.5'),
      ] },
  ];
};
