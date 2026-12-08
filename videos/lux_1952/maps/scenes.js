// «Скільки Німеччина заплатила євреям» — one map: talks at Wassenaar, March 1952 (Bonn · Israel · Claims Conference).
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
    { seg: 'm1', cam: [['start', 6, 51.5, 2000], ['вассенар', 5, 51.9, 2350, 2.2], ['делегації', 17, 43, 950, 2.8]],
      items: [
        yr('БЕРЕЗЕНЬ 1952'),
        fill(['528'], GOLD, 'нідерландах', 'end+0.5', { alpha: 0.65 }),
        lab('ВАССЕНАР', [1.6, 53.3], 'вассенар', 'end+0.5', { color: GOLD }),
        ic('treaty', [4.4, 52.2], 'вассенар', 'end+0.5', { size: 72 }),
        lab('БОНН · ФРН', [10.2, 50.4], 'західнонімецька', 'end+0.5', { color: BLUE }),
        ln([L.BONN, [5.9, 51.5], L.WAS], 'західнонімецька', 'end+0.5', { color: '#4a90d9', width: 7, dash: [14, 8], dur: 1.8 }),
        fill(['376'], BLUE, 'ізраїльська', 'end+0.5', { alpha: 0.7 }),
        lab('ІЗРАЇЛЬ', [34.9, 33.4], 'ізраїльська', 'end+0.5', { color: BLUE }),
        ln([L.TLV, [25, 38.5], [12, 45.5], L.WAS], 'ізраїльська', 'end+0.5', { color: '#fff', width: 7, dash: [14, 8], dur: 2.6 }),
        lab('З НЬЮ-ЙОРКА', [-7.5, 48.2], 'конференції', 'end+0.5', { color: GOLD }),
        ln([[-12, 49.5], L.WAS], 'конференції', 'end+0.5', { color: '#e8c547', width: 7, dash: [14, 8], dur: 1.8 }),
        co('ТРИ ДЕЛЕГАЦІЇ · ОДИН СТІЛ', 'делегації', 'end+0.5', { bg: GOLD }),
      ] },
  ];
};
