// «Навіщо Гітлеру була потрібна Україна» — one map: the 23 May 1941 guidelines split the USSR into a surplus south and a deficit north.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { MOS: [37.62, 55.75], LEN: [30.3, 59.94], KYIV: [30.52, 50.45], KHAR: [36.23, 49.99], BER: [13.4, 52.52], MINSK: [27.56, 53.9] };
  const SU = '#c0392b', GOLD = '#d4a017', GREY = '#6c7a89', DE = '#4a4a4a';
  const KUBAN = { ids: ['643'], poly: [[36.6, 47.1], [40.2, 47.6], [43.5, 46.6], [46.8, 45.6], [47.6, 43.6], [45.2, 42.4], [41.5, 43.2], [38.3, 44.3], [36.7, 45.2]] };
  const NORTH = { ids: ['643'], poly: [[27.6, 60.6], [31, 62.8], [37, 64.2], [44, 64.4], [50, 62.5], [51, 58.2], [48.5, 55.2], [43.5, 53.2], [38.5, 52.6], [33.8, 52.6], [31.5, 54.0], [30.8, 56.2], [28.2, 57.3]] };
  const reg = (e, color, at, until, alpha = 0.8) => ({ type: 'region', ids: e.ids, poly: e.poly, color, alpha, at, until });
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 104, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const glow = (ids, at, until) => ({ type: 'glow', ids, at, until });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: '#c0392b', y: 150, ...o });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.18, width: 8, color: '#fff', ...o });
  return [
    { seg: 'm1', cam: [['start', 33, 53, 1300], ['чорнозем', 37, 48, 2000, 2.2], ['ліси', 36, 57, 1800, 2.2], ['простий', 28, 53, 1200, 2.2], ['сибіру', 38, 55, 1000, 2]],
      items: [
        yr('1941'),
        fill(['643', '804', '112'], SU, 'start', 'end+0.5', { alpha: 0.28 }),
        fill(['276'], DE, 'start', 'end+0.5', { alpha: 0.7 }),
        fill(['804'], GOLD, 'чорнозем', 'end+0.5', { alpha: 0.8 }), glow(['804'], 'україна', 'кубань'),
        mapt('УКРАЇНА', [31, 49], 'україна', 'ліси', 44),
        reg(KUBAN, GOLD, 'кубань', 'end+0.5', 0.8), lab('КУБАНЬ', [39.6, 45.6], 'кубань', 'ліси', { color: '#9a7d0a' }),
        lab('ПІВНІЧНИЙ КАВКАЗ', [44.0, 43.9], 'кавказ', 'ліси', { color: '#9a7d0a' }),
        ic('wheat', [33.5, 48.2], 'вирощують', 'end+0.5', { size: 100 }), ic('wheat', [40.5, 46.2], 'вирощують+0.3', 'end+0.5', { size: 100 }),
        ic('grain_sack', [28.0, 49.4], 'вирощують+0.6', 'end+0.5', { size: 92 }),
        co('ЗОНА НАДЛИШКУ', 'надлишку', 'ліси', { bg: '#9a7d0a' }),
        fill(['112'], GREY, 'ліси', 'end+0.5', { alpha: 0.8 }), reg(NORTH, GREY, 'ліси', 'end+0.5', 0.8),
        ic('kremlin', L.MOS, 'москва', 'end+0.5', { size: 100 }), lab('МОСКВА', [37.62, 54.9], 'москва', 'end+0.5', { color: '#4d5656' }),
        ic('winter_palace', L.LEN, 'ленінград', 'end+0.5', { size: 100 }), lab('ЛЕНІНГРАД', [30.3, 59.1], 'ленінград', 'end+0.5', { color: '#4d5656' }),
        ic('factory', [44.0, 56.3], 'промислові', 'end+0.5', { size: 92 }),
        arr([34.5, 49.6], [37.3, 55.0], 'завозять', 'перерізати', { color: GOLD, width: 11, bend: 0.1 }),
        arr([31.0, 50.2], [30.4, 59.0], 'завозять+0.4', 'перерізати', { color: GOLD, width: 9, bend: -0.12 }),
        co('ЗОНА НЕСТАЧІ', 'нестачі', 'простий', { bg: '#4d5656' }),
        co('ПЕРЕРІЗАТИ ПОТІК ЗЕРНА НА ПІВНІЧ', 'перерізати', 'рейх'),
        ic('ger_ww2', [34.2, 52.4], 'перерізати', 'end+0.5', { size: 108 }),
        arr([30.0, 49.0], [14.2, 52.2], 'рейх', 'end+0.5', { color: GOLD, width: 13, bend: -0.15 }),
        ic('train', [22.0, 51.2], 'рейх+0.4', 'end+0.5', { size: 100 }),
        ic('reichstag', L.BER, 'рейх', 'end+0.5', { size: 100 }), lab('РЕЙХ', [13.4, 51.5], 'рейх', 'end+0.5', { color: '#333' }),
        ic('ger_ww2', [28.4, 47.0], 'вермахту', 'end+0.5', { size: 100 }),
        co('ПОСТАЧАННЯ ПІВНОЧІ — ПРИПИНИТИ', 'постачання', 'зайвими', { bg: '#7a1f1f' }),
        co('«ЗАЙВІ» МІСТА', 'зайвими', 'end+0.5', { bg: '#7a1f1f' }),
        ic('grave_cross', [33.5, 57.8], 'зайвими', 'end+0.5', { size: 92 }),
        arr([39.5, 56.5], [56.0, 57.5], 'сибіру', 'end+0.5', { color: GREY, width: 9, bend: 0.12 }),
        lab('ДО СИБІРУ', [54.0, 58.6], 'сибіру', 'end+0.5', { color: '#7a1f1f' }),
      ] },
  ];
};
