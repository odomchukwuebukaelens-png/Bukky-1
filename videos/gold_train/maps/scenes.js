// «Золотий потяг»: m1 Budapest → Zirc/Óbányapuszta → Brennbergbánya (Oct–Dec 1944);
// m2 March–May 1945: train Brennberg → Austrian Alps → Böckstein/Werfen, Toldi's trucks → Tyrol / Swiss border;
// m3 December 1947: crates Salzburg → New York (Staten Island).
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { BUD: [19.04, 47.50], ZIR: [17.87, 47.26], OBA: [17.80, 47.21], BRE: [16.49, 47.66], SOP: [16.59, 47.68],
    BOE: [13.12, 47.08], WER: [13.19, 47.47], SAL: [13.04, 47.80], INN: [11.39, 47.27], STA: [10.27, 47.13], FEL: [9.60, 47.24],
    NYC: [-74.07, 40.60] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a', ROUTE = '#e8c547';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  return [
    { seg: 'm1', cam: [['start', 18.6, 47.4, 6000], ['зірца', 18.2, 47.35, 7000, 2.4], ['бреннбергбаню', 17.6, 47.45, 6200, 2.6]],
      items: [
        yr('ЖОВТЕНЬ — ГРУДЕНЬ 1944'),
        fill(['348'], RED, 'start', 'end+0.5', { alpha: 0.35 }),
        fill(['040'], GREY, 'start', 'end+0.5', { alpha: 0.3 }),
        ic('moneybag', L.BUD, 'будапешта', 'end+0.5', { size: 70 }),
        lab('БУДАПЕШТ', [19.35, 47.8], 'будапешта', 'end+0.5', { color: '#e05050' }),
        ln([L.BUD, [18.5, 47.5], L.ZIR], 'зірца', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 1.8 }),
        ic('train', L.ZIR, 'зірца', 'end+0.5', { size: 66 }),
        lab('ЗІРЦ · ОБАНЬЯПУСТА', [17.85, 46.98], 'обаньяпуста', 'end+0.5', { color: GOLD }),
        ln([L.ZIR, [17.1, 47.6], L.BRE], 'бреннбергбаню', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.0 }),
        ic('sealed_wagon', L.BRE, 'бреннбергбаню', 'end+0.5', { size: 70 }),
        lab('БРЕННБЕРГБАНЯ', [16.6, 47.93], 'бреннбергбаню', 'end+0.5', { color: GOLD }),
        co('22 ВАГОНИ · БРЕННБЕРГ · 16 ГРУДНЯ 1944', 'кордоні', 'end+0.5'),
      ] },
    { seg: 'm2', cam: [['start', 15.2, 47.3, 7000], ['вантажівки', 14.6, 47.3, 6400, 2.4], ['тиролю', 12.6, 47.15, 5400, 2.6]],
      items: [
        yr('30 БЕРЕЗНЯ — 16 ТРАВНЯ 1945'),
        fill(['040'], GREY, 'start', 'end+0.5', { alpha: 0.3 }),
        fill(['348'], RED, 'start', 'end+0.5', { alpha: 0.3 }),
        ic('train', L.BRE, 'start', 'end+0.5', { size: 70 }),
        lab('БРЕННБЕРГ', [17.5, 47.85], 'start', 'end+0.5', { color: GOLD }),
        ic('us_truck', [15.8, 47.2], 'вантажівки', 'end+0.5', { size: 64 }),
        lab('ТОЛДІ · ВАНТАЖІВКИ', [16.6, 46.85], 'вантажівки', 'end+0.5', { color: '#e05050', size: 32 }),
        ln([L.BRE, [14.6, 47.7], L.SAL, L.WER, L.BOE], 'авара', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.4 }),
        lab('ПОТЯГ · ЛАСЛО АВАР', [14.6, 48.15], 'авара', 'end+0.5', { color: GOLD, size: 32 }),
        lab('ВЕРФЕН', [13.95, 47.5], 'авара', 'end+0.5', { size: 30 }),
        lab('БЕКШТАЙН · ТАУЕРН', [12.6, 46.72], 'авара', 'end+0.5', { size: 30 }),
        ln([L.BRE, [14.0, 47.1], L.INN, L.STA, L.FEL], 'тиролю', 'end+0.5', { color: '#e05050', width: 7, dash: [10, 8], dur: 2.4 }),
        lab('ТИРОЛЬ', [11.4, 47.62], 'тиролю', 'end+0.5', { size: 30 }),
        fill(['756'], GREY, 'швейцарського', 'end+0.5', { alpha: 0.5 }),
        lab('ШВЕЙЦАРІЯ · НЕ ПУСКАЄ', [8.4, 46.55], 'швейцарського', 'end+0.5', { color: '#e05050', size: 30 }),
        co('ТОЛДІ ЗАБИРАЄ НАЙЦІННІШЕ', 'кордону', 'end+0.5'),
      ] },
    { seg: 'm3', cam: [['start', 10, 48, 900], ['нью-йорка', -30, 46, 420, 2.6]],
      items: [
        yr('ГРУДЕНЬ 1947'),
        fill(['040'], GREY, 'start', 'end+0.5', { alpha: 0.3 }),
        ic('sealed_wagon', L.SAL, 'start', 'end+0.5', { size: 64 }),
        lab('ЗАЛЬЦБУРГ', [13.0, 48.5], 'start', 'end+0.5', { color: GOLD }),
        fill(['840'], BLUE, 'нью-йорка', 'end+0.5', { alpha: 0.3 }),
        ln([L.SAL, [8.5, 53.5], [-20, 52], L.NYC], 'нью-йорка', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.6 }),
        ic('cargo_ship', [-35, 49], 'нью-йорка', 'end+0.5', { size: 70 }),
        ic('banknotes', L.NYC, 'стейтен-айленд', 'end+0.5', { size: 66 }),
        lab('НЬЮ-ЙОРК · СТЕЙТЕН-АЙЛЕНД', [-74, 42.5], 'стейтен-айленд', 'end+0.5', { color: GOLD }),
        co('АУКЦІОНИ В НЬЮ-ЙОРКУ · ЧЕРВЕНЬ 1948', 'океан', 'end+0.5'),
      ] },
  ];
};
