// How much did Germany pay the Jews — one map: talks at Wassenaar, March 1952 (Bonn · Israel · Claims Conference).
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { BONN: [7.1, 50.73], WAS: [4.4, 52.15], TLV: [34.78, 32.08], LON: [-0.13, 51.5] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  return [
    // m1 — neutral ground in the Netherlands; three delegations converge on Wassenaar
    { seg: 'm1', cam: [['start', 6, 51.5, 2000], ['wassenaar', 5, 51.9, 2350, 2.2], ['delegations', 17, 43, 950, 2.8]],
      items: [
        yr('MARCH 1952'),
        fill(['528'], GOLD, 'netherlands', 'end+0.5', { alpha: 0.65 }),
        lab('WASSENAAR', [1.6, 53.3], 'wassenaar', 'end+0.5', { color: GOLD }),
        ic('treaty', [4.4, 52.2], 'wassenaar', 'end+0.5', { size: 72 }),
        lab('BONN · WEST GERMANY', [10.2, 50.4], 'german', 'end+0.5', { color: BLUE }),
        ln([L.BONN, [5.9, 51.5], L.WAS], 'german', 'end+0.5', { color: '#4a90d9', width: 7, dash: [14, 8], dur: 1.8 }),
        fill(['376'], BLUE, 'israeli', 'end+0.5', { alpha: 0.7 }),
        lab('ISRAEL', [34.9, 33.4], 'israeli', 'end+0.5', { color: BLUE }),
        ln([L.TLV, [25, 38.5], [12, 45.5], L.WAS], 'israeli', 'end+0.5', { color: '#fff', width: 7, dash: [14, 8], dur: 2.6 }),
        lab('FROM NEW YORK', [-7.5, 48.2], 'claims', 'end+0.5', { color: GOLD }),
        ln([[-12, 49.5], L.WAS], 'claims', 'end+0.5', { color: '#e8c547', width: 7, dash: [14, 8], dur: 1.8 }),
        co('THREE DELEGATIONS · ONE TABLE', 'delegations', 'end+0.5', { bg: GOLD }),
      ] },
  ];
};
