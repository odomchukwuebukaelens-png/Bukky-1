// «Банк Англії віддав Гітлеру золото Чехословаччини» — m1: the order Prague → Basel (BIS) → London (Bank of England), March 1939;
// m3: the gold leaves account No.17 — Brussels, Amsterdam, London market → Reich; m2: February 1982 — New York / London → Zurich → Prague.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { PRA: [14.42, 50.08], BAS: [7.59, 47.56], LON: [-0.09, 51.51], BRU: [4.35, 50.85], AMS: [4.9, 52.37],
    BER: [13.4, 52.52], NYC: [-74.0, 40.71], ZUR: [8.54, 47.37] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a', ROUTE = '#e8c547';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  return [
    { seg: 'm1', cam: [['start', 8, 50.2, 2100], ['базеля', 9, 49.2, 2300, 2.4], ['лондоні', 5.5, 50.4, 1900, 2.6]],
      items: [
        yr('БЕРЕЗЕНЬ 1939'),
        fill(['203', '703'], RED, 'start', 'end+0.5', { alpha: 0.45 }),
        fill(['276', '040'], GREY, 'start', 'end+0.5', { alpha: 0.35 }),
        ic('treaty', L.PRA, 'празі', 'end+0.5', { size: 70 }),
        lab('ПРАГА · НАКАЗ 18 БЕРЕЗНЯ', [14.4, 49.3], 'празі', 'end+0.5', { color: '#e05050' }),
        ln([L.PRA, [11.5, 48.6], L.BAS], 'базеля', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.0 }),
        ic('scroll', L.BAS, 'базеля', 'end+0.5', { size: 66 }),
        lab('БАЗЕЛЬ · БАНК МІЖНАРОДНИХ РОЗРАХУНКІВ', [7.6, 46.75], 'базеля', 'end+0.5', { color: GOLD, size: 34 }),
        ln([L.BAS, [3.5, 49.6], L.LON], 'лондоні', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.2 }),
        ic('coins', L.LON, 'лондоні', 'end+0.5', { size: 74 }),
        lab('ЛОНДОН · БАНК АНГЛІЇ', [-0.1, 52.4], 'лондоні', 'end+0.5', { color: GOLD }),
        co('РАХУНОК № 2 → РАХУНОК № 17', 'англії', 'end+0.5'),
      ] },
    { seg: 'm3', cam: [['start', 2.6, 51.6, 3600], ['лондонському', 5, 51.6, 2600, 2.4], ['рейх', 7, 51.8, 2200, 2.4]],
      items: [
        yr('21–31 БЕРЕЗНЯ 1939'),
        ic('coins', L.LON, 'start', 'end+0.5', { size: 74 }),
        lab('ЛОНДОН · РАХУНОК № 17', [-0.1, 52.35], 'start', 'end+0.5', { color: GOLD }),
        fill(['056'], BLUE, 'бельгії', 'end+0.5', { alpha: 0.4 }),
        ln([L.LON, [2.3, 51.5], L.BRU], 'бельгії', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 1.6 }),
        lab('БРЮССЕЛЬ', [4.4, 50.4], 'бельгії', 'end+0.5'),
        fill(['528'], BLUE, 'нідерландського', 'end+0.5', { alpha: 0.4 }),
        ln([L.LON, [2.5, 52.3], L.AMS], 'нідерландського', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 1.6 }),
        lab('АМСТЕРДАМ', [4.9, 52.8], 'нідерландського', 'end+0.5'),
        ic('banknotes', [-1.6, 51.2], 'лондонському', 'end+0.5', { size: 62 }),
        lab('ПРОДАЖ У ЛОНДОНІ', [-1.6, 50.7], 'лондонському', 'end+0.5', { size: 32 }),
        fill(['276'], RED, 'рейх', 'end+0.5', { alpha: 0.5 }),
        ln([L.BRU, [9, 52], L.BER], 'рейх', 'end+0.5', { color: ROUTE, width: 7, dash: [12, 7], dur: 1.8 }),
        ic('factory', L.BER, 'рейх', 'end+0.5', { size: 70 }),
        lab('РЕЙХ · ВАЛЮТА І СИРОВИНА', [13.4, 53.0], 'рейх', 'end+0.5', { color: '#e05050' }),
        co('≈ £4 МЛН → БЕЛЬГІЯ І НІДЕРЛАНДИ · РЕШТА ПРОДАНА', 'європі', 'end+0.5'),
      ] },
    { seg: 'm2', cam: [['start', -32, 47, 430], ['федерального', -55, 44, 620, 2.4], ['англії', -8, 49.5, 700, 2.4], ['цюрих', 9, 49, 1900, 2.6]],
      items: [
        yr('ЛЮТИЙ 1982'),
        fill(['840'], BLUE, 'start', 'end+0.5', { alpha: 0.3 }),
        fill(['826'], BLUE, 'start', 'end+0.5', { alpha: 0.3 }),
        fill(['756'], GREY, 'швейцарії', 'end+0.5', { alpha: 0.4 }),
        ic('coins', L.NYC, 'федерального', 'end+0.5', { size: 70 }),
        lab('НЬЮ-ЙОРК · ФРС', [-74, 42.3], 'федерального', 'end+0.5', { color: GOLD }),
        ln([L.NYC, [-40, 52], L.ZUR], 'кеннеді', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.6 }),
        ic('c47', [-38, 51], 'кеннеді', 'end+0.5', { size: 62 }),
        ic('coins', L.LON, 'англії', 'end+0.5', { size: 66 }),
        lab('ЛОНДОН · БАНК АНГЛІЇ', [-0.1, 52.6], 'англії', 'end+0.5', { color: GOLD }),
        ln([L.LON, [4, 49.8], L.ZUR], 'англії', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 1.8 }),
        lab('ЦЮРИХ', [8.5, 46.8], 'літаків', 'end+0.5'),
        fill(['203', '703'], RED, 'літаків', 'end+0.5', { alpha: 0.45 }),
        ln([L.ZUR, [11.8, 49.2], L.PRA], 'літаків', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 1.8 }),
        lab('ПРАГА', [14.4, 50.6], 'літаків', 'end+0.5', { color: '#e05050' }),
        co('18,4 Т ЗОЛОТА · ДОДОМУ ЧЕРЕЗ 43 РОКИ', 'літаків', 'end+0.5'),
      ] },
  ];
};
