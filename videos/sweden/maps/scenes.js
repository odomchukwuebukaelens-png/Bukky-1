// Why Hitler never invaded Sweden — maps.
// m1 the ore routes (Kiruna → Luleå / Narvik → Germany), m2 the Allied plan of 1940 via Narvik and the ore railway,
// m3 Sweden surrounded after 9 April 1940, m4 the Engelbrecht division's transit June–July 1941, m5 the leave trains end, August 1943.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { KIR: [20.22, 67.86], GAL: [20.66, 67.13], LUL: [22.15, 65.58], NAR: [17.43, 68.44], HAP: [24.14, 65.84],
              STO: [18.07, 59.33], OSL: [10.75, 59.91], CPH: [12.57, 55.68], TRE: [13.16, 55.37], SAS: [13.64, 54.52],
              LUB: [10.69, 53.87], STE: [14.55, 53.43], HAM: [9.99, 53.55], CHA: [12.29, 59.88], TRD: [10.4, 63.43],
              BER: [13.4, 52.52], HEL: [24.94, 60.17], OXE: [17.1, 58.67] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a', GREEN = '#2f5d3a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 76, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.15, width: 9, color: '#e04a3a', ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 50, bg: RED, y: 150, ...o });
  const RAIL_N = [L.KIR, [19.3, 68.3], [18.3, 68.42], L.NAR];
  const RAIL_L = [L.KIR, L.GAL, [21.3, 66.4], L.LUL];
  const SEA_N = [L.NAR, [14.6, 67.7], [12.7, 66.1], [10.6, 64.6], [7.6, 63.1], [5.0, 61.2], [4.9, 59.2], [6.6, 58.0], [8.1, 57.0], [7.9, 55.2], [8.6, 54.1]];
  const SEA_L = [L.LUL, [20.6, 63.6], [19.1, 61.6], [19.6, 59.6], [18.6, 57.6], [15.6, 55.6], [12.6, 54.5], [10.9, 54.0]];
  const SWE_RAIL = [[11.67, 58.94], [12.3, 58.3], [12.0, 57.7], [12.9, 56.6], L.TRE];
  return [
    // m1 — the two ore ports
    { seg: 'm1', cam: [['start', 16, 63, 1150], ['narvik', 15, 64, 1150, 2.2]],
      items: [
        yr('1939'),
        fill(['752'], BLUE, 'start', 'end+0.5', { alpha: 0.35 }), fill(['276'], RED, 'start', 'end+0.5', { alpha: 0.45 }),
        mapt('SWEDEN', [15.5, 62.6], 'start', 'end+0.5', 42), mapt('NORWAY', [9.2, 61.6], 'start', 'end+0.5', 38),
        mapt('GERMANY', [10.8, 52.0], 'start', 'end+0.5', 38), mapt('FINLAND', [26.5, 63.2], 'start', 'end+0.5', 34),
        ic('steelworks', [20.6, 67.6], 'start', 'end+0.5', { size: 64 }), lab('KIRUNA · GÄLLIVARE', [21.9, 68.3], 'start', 'end+0.5', { color: GOLD }),
        ln(RAIL_L, 'ports', 'end+0.5', { color: GOLD, width: 6, dur: 1.6 }), ln(RAIL_N, 'ports', 'end+0.5', { color: GOLD, width: 6, dur: 1.2 }),
        lab('LULEÅ', [23.4, 65.2], 'luleå', 'end+0.5', { color: BLUE }), ic('frozen_port', [22.6, 64.6], 'froze', 'end+0.5', { size: 70 }),
        co('FROZEN ABOUT HALF THE YEAR', 'froze', 'narvik', { bg: BLUE }),
        lab('NARVIK', [16.0, 69.1], 'narvik', 'end+0.5', { color: RED }),
        co('OPEN ALL WINTER', 'gulf', 'ships', { bg: RED }),
        ln(SEA_N, 'ships', 'end+0.5', { color: '#e04a3a', width: 6, dash: [12, 8], dur: 3.5 }),
        ic('cargo_ship', [7.2, 62.6], 'islands', 'end+0.5', { size: 62 }),
        co('INSIDE NORWEGIAN WATERS → GERMANY', 'islands', 'end+0.5'),
      ] },
    // m2 — the Allied plan, spring 1940
    { seg: 'm2', cam: [['start', 20, 65.5, 1700], ['battlefield', 17, 62, 1100, 2.2]],
      items: [
        yr('FEBRUARY–MARCH 1940'),
        fill(['578'], GREY, 'start', 'end+0.5', { alpha: 0.35 }), fill(['752'], BLUE, 'start', 'end+0.5', { alpha: 0.35 }),
        fill(['246'], GREEN, 'start', 'end+0.5', { alpha: 0.4 }), fill(['643'], RED, 'start', 'end+0.5', { alpha: 0.35 }),
        mapt('NORWAY', [13.8, 66.0], 'start', 'end+0.5', 34), mapt('SWEDEN', [17.5, 64.3], 'start', 'end+0.5', 38), mapt('FINLAND', [26.8, 64.6], 'start', 'end+0.5', 34),
        ic('brit_inf', [15.4, 68.9], 'start', 'end+0.5', { size: 70 }), lab('NARVIK', [16.2, 69.5], 'start', 'end+0.5', { color: RED }),
        arr(L.NAR, L.KIR, 'permission', 'end+0.5', { bend: 0.05, color: '#3a7bd5' }),
        arr(L.KIR, [26.5, 66.8], 'territory', 'end+0.5', { bend: 0.1, color: '#3a7bd5' }),
        co('ALLIED PLAN: NARVIK → KIRUNA → FINLAND', 'permission', 'refused', { bg: BLUE }),
        co('NORWAY AND SWEDEN: NO', 'refused', 'kiruna', { bg: GREY }),
        ic('steelworks', [20.6, 67.6], 'kiruna', 'end+0.5', { size: 64 }), lab('THE MINES', [21.9, 68.3], 'kiruna', 'end+0.5', { color: GOLD }),
        ic('ger_ww2', [12.5, 55.0], 'germany', 'end+0.5', { size: 70 }),
        co('A BATTLEFIELD IN SCANDINAVIA', 'battlefield', 'march', { bg: RED }),
        co('12 MARCH 1940: "SEMI-PEACEFUL" LANDING', 'march', 'end+0.5', { bg: BLUE }),
      ] },
    // m3 — Sweden surrounded, April 1940
    { seg: 'm3', cam: [['start', 15, 61, 1150]],
      items: [
        yr('9 APRIL 1940'),
        fill(['276'], RED, 'start', 'end+0.5', { alpha: 0.55 }),
        fill(['752'], BLUE, 'start', 'end+0.5', { alpha: 0.4 }), mapt('SWEDEN', [16.0, 62.6], 'start', 'end+0.5', 44),
        fill(['578'], RED, 'surrounded', 'end+0.5', { alpha: 0.5 }), fill(['208'], RED, 'surrounded', 'end+0.5', { alpha: 0.55 }),
        mapt('NORWAY', [9.2, 61.6], 'surrounded', 'end+0.5', 36), mapt('DENMARK', [9.3, 56.2], 'denmark', 'end+0.5', 30),
        co('SURROUNDED', 'surrounded', 'trade', { bg: RED }),
        ic('ger_ww2', [10.7, 60.6], 'denmark', 'end+0.5', { size: 62 }), ic('warship', [11.3, 57.6], 'entrances', 'end+0.5', { size: 62 }),
        lab('NARVIK', [16.0, 69.1], 'narvik', 'end+0.5', { color: RED }),
        ic('cargo_ship', [3.5, 58.0], 'trade', 'end+0.5', { size: 60 }),
        ln([[2.0, 57.0], [8.0, 57.5], [11.5, 57.7]], 'trade', 'end+0.5', { color: '#e04a3a', width: 6, dash: [10, 8], dur: 1.5 }),
        co('TRADE WITH THE WEST: CUT', 'trade', 'coal', { bg: GREY }),
        co('COAL · OIL · CHEMICALS: ONLY WITH GERMAN PERMISSION', 'coal', 'end+0.5', { bg: RED, size: 44 }),
      ] },
    // m4 — the Engelbrecht division, June–July 1941
    { seg: 'm4', cam: [['start', 17, 62, 1050], ['ore', 15, 61, 1050]],
      items: [
        yr('JUNE–JULY 1941'),
        fill(['578', '208', '276'], RED, 'start', 'end+0.5', { alpha: 0.45 }), fill(['752'], BLUE, 'start', 'end+0.5', { alpha: 0.35 }),
        fill(['246'], GREEN, 'start', 'end+0.5', { alpha: 0.4 }),
        mapt('SWEDEN', [15.0, 62.6], 'start', 'end+0.5', 40), mapt('FINLAND', [26.8, 63.2], 'start', 'end+0.5', 34),
        ic('sealed_wagon', [11.0, 60.4], 'start', 'end+0.5', { size: 64 }),
        ln([L.CHA, [14.5, 60.6], [16.0, 61.4], [17.0, 62.6], [17.6, 63.4], [19.7, 64.4], L.LUL, L.HAP], 'crossed', 'end+0.5', { color: '#e04a3a', width: 7, dur: 4.0 }),
        co('163rd INFANTRY DIVISION · ABOUT 15,000 MEN', 'start', 'guarded', { bg: RED, size: 44 }),
        lab('HAPARANDA', [24.4, 66.4], 'haparanda', 'end+0.5', { color: RED }), ic('ger_ww2', [25.7, 66.3], 'haparanda', 'end+0.5', { size: 60 }),
        ic('swe_inf', [16.5, 61.0], 'guarded', 'end+0.5', { size: 60 }),
        co('"A SINGLE EXCEPTION"', 'exception', 'ore', { bg: GREY }),
        co('ORE · RAILWAYS · TERRITORY', 'ore', 'end+0.5', { bg: GOLD }),
      ] },
    // m5 — the leave trains stop, August 1943
    { seg: 'm5', cam: [['start', 14, 59, 1250]],
      items: [
        yr('1943'),
        fill(['578', '208', '276'], RED, 'start', 'end+0.5', { alpha: 0.45 }), fill(['752'], BLUE, 'start', 'end+0.5', { alpha: 0.4 }),
        mapt('SWEDEN', [16.0, 62.6], 'start', 'end+0.5', 40), mapt('NORWAY', [9.0, 61.6], 'start', 'end+0.5', 34), mapt('GERMANY', [11.0, 52.2], 'start', 'end+0.5', 34),
        ln([L.OSL, [11.67, 58.94], ...SWE_RAIL.slice(1), L.SAS], 'start', 'end+0.5', { color: '#e04a3a', width: 7, dur: 2.5 }),
        ln([L.TRD, [12.3, 63.3], [14.6, 63.2], [17.0, 62.6], [16.5, 60.5], L.STO, [15.6, 58.4], [13.6, 56.0], L.TRE], 'start', 'end+0.5', { color: '#e04a3a', width: 5, dur: 2.5 }),
        ic('train', [12.6, 57.4], 'start', 'end+0.5', { size: 64 }),
        co('THE LEAVE TRAINS · 1940–1943', 'start', 'transit', { bg: RED }),
        co('STOCKHOLM TO BERLIN: IT MUST END', 'transit', 'twentieth', { bg: BLUE }),
        co('20 AUGUST 1943: THE LAST TRAIN', 'twentieth', 'million', { bg: BLUE }),
        co('MORE THAN 2,000,000 JOURNEYS', 'million', 'end+0.5', { bg: GREY }),
      ] },
  ];
};
