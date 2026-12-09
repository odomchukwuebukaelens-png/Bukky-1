// «8 км від крематоріїв» — one map: 15th Air Force from Foggia to the Silesian oil targets around Auschwitz, 1944.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { FOG: [15.55, 41.46], AUS: [19.2, 50.03], BLE: [18.33, 50.35], CZE: [19.0, 49.88], TRZ: [19.47, 50.16], BUD: [19.04, 47.5], KOS: [21.26, 48.72] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  return [
    { seg: 'm1', cam: [['start', 17, 46, 1500], ['фоджі', 16, 44.5, 1700, 2.2], ['нафтові', 18.6, 48.6, 3200, 2.4], ['тшебіню', 19.0, 50.1, 9000, 2.6]],
      items: [
        yr('1944'),
        fill(['380'], BLUE, 'фоджі', 'end+0.5', { alpha: 0.55 }),
        lab('ФОДЖА · АЕРОДРОМИ США', [15.6, 40.6], 'фоджі', 'end+0.5', { color: BLUE }),
        ic('c47', L.FOG, 'фоджі', 'end+0.5', { size: 72 }),
        ln([L.FOG, [17.2, 44.5], [18.6, 48.0], L.BLE], 'п\'ятнадцяті', 'end+0.5', { color: '#4a90d9', width: 7, dash: [14, 8], dur: 2.4 }),
        ln([L.FOG, [17.6, 44.5], [19.0, 47.8], L.CZE], 'п\'ятнадцяті', 'end+0.5', { color: '#4a90d9', width: 7, dash: [14, 8], dur: 2.6 }),
        ic('oil_barrel', L.BLE, 'нафтові', 'end+0.5', { size: 60 }),
        lab('БЛЕХГАММЕР', [18.33, 50.5], 'нафтові', 'end+0.5', { color: GOLD }),
        ic('oil_barrel', L.CZE, 'нафтові', 'end+0.5', { size: 60 }),
        lab('ЧЕХОВІЦЕ', [18.75, 49.76], 'нафтові', 'end+0.5', { color: GOLD }),
        ic('oil_barrel', L.TRZ, 'нафтові', 'end+0.5', { size: 60 }),
        lab('ТШЕБІНЯ', [19.75, 50.3], 'нафтові', 'end+0.5', { color: GOLD }),
        ic('watchtower', L.AUS, 'тшебіню', 'end+0.5', { size: 78 }),
        lab('ОСВЕНЦИМ', [19.45, 49.94], 'тшебіню', 'end+0.5', { color: '#e05050' }),
        co('ПОНАД 1000 КМ · ЦІЛІ ПОРУЧ З ТАБОРОМ', 'кількох', 'end+0.5'),
      ] },
  ];
};
