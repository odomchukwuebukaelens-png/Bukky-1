// «Чому Кастро так і не повернув Гуантанамо» — one map: the Caribbean, Guantánamo Bay, the Windward Passage, the route to Panama, the fence.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { GTMO: [-75.15, 19.95], HAV: [-82.37, 23.13], KW: [-81.78, 24.55], PAN: [-79.6, 9.1], WP: [-73.9, 20.1] };
  const CU = '#c0392b', US = '#2e6da4', GR = '#3a3a3a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 100, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const glow = (ids, at, until) => ({ type: 'glow', ids, at, until });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: '#7a1f1f', y: 150, ...o });
  return [
    { seg: 'm1', cam: [['start', -78, 21.5, 2600], ['флориди', -79, 22.5, 2000, 2.2], ['панамський', -77, 16.5, 1500, 2.4], ['завширшки', -74.6, 20.2, 4200, 2.4], ['база', -75.15, 19.95, 9000, 2.6]],
      items: [
        yr('1898'),
        fill(['192'], CU, 'start', 'end+0.5', { alpha: 0.55 }), glow(['192'], 'start', 'південно'),
        mapt('КУБА', [-79.5, 21.9], 'start', 'база', 46),
        ic('warship', L.GTMO, 'лежить', 'end+0.5', { size: 96 }), lab('БУХТА ГУАНТАНАМО', [-75.15, 19.45], 'лежить', 'база', { color: '#7a1f1f' }),
        lab('ГАВАНА', [-82.37, 22.75], 'південно', 'панамський', { color: '#333' }),
        fill(['840'], US, 'флориди', 'end+0.5', { alpha: 0.5 }), lab('ФЛОРИДА · США', [-81.5, 26.6], 'флориди', 'панамський', { color: '#1f4e79' }),
        { type: 'line', pts: [L.GTMO, [-78.5, 22.5], L.KW], at: 'флориди', until: 'панамський', color: '#fff', width: 6, dash: [12, 10], dur: 2 },
        co('≈ 800 КМ ДО ФЛОРИДИ', 'вісімсот', 'навітряна'),
        fill(['332', '214', '388', '044'], GR, 'навітряна', 'end+0.5', { alpha: 0.6 }),
        lab('ГАЇТІ', [-72.6, 19.0], 'гаїті', 'база', { color: '#333' }), lab('ЯМАЙКА', [-77.3, 18.1], 'гаїті', 'база', { color: '#333' }),
        co('НАВІТРЯНА ПРОТОКА', 'навітряна', 'панамський', { bg: '#9a7d0a' }),
        fill(['591'], US, 'панамський', 'end+0.5', { alpha: 0.5 }), lab('ПАНАМСЬКИЙ КАНАЛ', [-79.6, 8.4], 'панамський', 'завширшки', { color: '#1f4e79' }),
        ic('cargo_ship', [-73.2, 23.0], 'панамський+0.6', 'завширшки', { size: 96 }),
        { type: 'line', pts: [[-71.5, 26.5], L.WP, [-74.6, 18.6], [-77.5, 13.5], L.PAN], at: 'панамський+0.4', until: 'end+0.5', color: '#f5c542', width: 8, dash: [14, 10], dur: 3 },
        co('ШЛЯХ З АТЛАНТИКИ ДО ПАНАМИ', 'світу', 'завширшки', { bg: '#1f4e79' }),
        co('≈ 80 КМ', 'вісімдесяти', 'база', { bg: '#9a7d0a' }),
        ic('flag_us', [-75.05, 20.1], 'база', 'end+0.5', { size: 80 }),
        co('ПАРКАН ≈ 28 КМ · МІННІ ПОЛЯ', 'паркан', 'end+0.5'),
        ic('watchtower', [-75.05, 20.02], 'кубинська', 'end+0.5', { size: 84 }),
      ] },
  ];
};
