// «Куди зникло золото Гітлера?» — m1: Belgian gold France → Dakar → Kayes → Sahara → Algiers → Marseille → Berlin (1940–1942);
// m2: April 1945 — the Reich's gold scatters (Merkers, Mittenwald, Franzensfeste, Spital am Pyhrn, Berlin).
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { BRU: [4.35, 50.85], LOR: [-3.37, 47.75], DAK: [-17.44, 14.69], THI: [-16.93, 14.79], KAY: [-11.44, 14.45],
    BAM: [-8.0, 12.65], GAO: [-0.04, 16.27], BEC: [-2.22, 31.6], ALG: [3.06, 36.75], MAR: [5.37, 43.3], BER: [13.4, 52.52],
    MER: [10.11, 50.82], MUN: [11.58, 48.14], MIT: [11.26, 47.44], FRZ: [11.6, 46.79], SPI: [14.34, 47.66], BUD: [19.04, 47.5] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a', ROUTE = '#e8c547';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  return [
    { seg: 'm1', cam: [['start', -4, 34, 760], ['дакару', -13.5, 15.2, 3200, 2.4], ['сахару', -4, 30, 820, 2.6], ['марселя', 2, 40, 760, 2.4]],
      items: [
        yr('1940–1942'),
        fill(['056'], GOLD, 'start', 'end+0.5', { alpha: 0.7 }),
        fill(['250'], GREY, 'start', 'end+0.5', { alpha: 0.45 }),
        lab('БЕЛЬГІЯ', [4.6, 51.4], 'start', 'end+0.5', { color: GOLD }),
        ln([L.LOR, [-11, 40], [-19, 25], L.DAK], 'start', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.6 }),
        ic('cargo_ship', [-14.5, 33], 'start', 'тієса', { size: 70 }),
        fill(['686', '466'], BLUE, 'дакару', 'end+0.5', { alpha: 0.4 }),
        ic('cargo_ship', L.DAK, 'дакару', 'end+0.5', { size: 66 }),
        lab('ДАКАР', [-17.2, 16.0], 'дакару', 'end+0.5'),
        ln([L.DAK, L.THI, L.KAY], 'тієса', 'end+0.5', { color: ROUTE, width: 7, dash: [12, 7], dur: 2.0 }),
        lab('ТІЄС', [-16.6, 13.7], 'тієса', 'сахару', { size: 34 }),
        ic('coins', L.KAY, 'каєса', 'end+0.5', { size: 70 }),
        lab('КАЄС', [-11.2, 13.3], 'каєса', 'end+0.5', { color: GOLD }),
        mapt('ФРАНЦУЗЬКА ЗАХІДНА АФРИКА', [-8, 19.5], 'дакару', 'сахару', 34),
        ln([L.KAY, L.BAM, [-4, 14.2], L.GAO, [0.5, 22], L.BEC, L.ALG], 'сахару', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 3.0 }),
        ic('us_truck', [-0.2, 24.5], 'сахару', 'end+0.5', { size: 70 }),
        mapt('САХАРА', [-9, 21.5], 'сахару', 'end+0.5', 46),
        lab('АЛЖИР', [3.1, 35.6], 'алжиру', 'end+0.5'),
        ln([L.ALG, L.MAR], 'марселя', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 1.6 }),
        lab('МАРСЕЛЬ', [5.4, 42.4], 'марселя', 'end+0.5'),
        fill(['276'], RED, 'берліна', 'end+0.5', { alpha: 0.55 }),
        ln([L.MAR, [8.5, 47.5], L.BER], 'берліна', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.0 }),
        ic('reichstag', L.BER, 'берліна', 'end+0.5', { size: 76 }),
        lab('БЕРЛІН · РЕЙХСБАНК', [13.4, 53.6], 'берліна', 'end+0.5', { color: '#e05050' }),
        co('ПОНАД 200 МЛН $ · ПІВТОРА РОКУ В ДОРОЗІ', 'подорож', 'end+0.5'),
      ] },
    { seg: 'm2', cam: [['start', 12, 50.4, 3400], ['мюнхена', 12, 48.4, 4400, 2.4], ['угорське', 13.8, 48.3, 3800, 2.4], ['берліні', 13, 49.7, 3000, 2.4]],
      items: [
        yr('КВІТЕНЬ 1945'),
        fill(['276'], RED, 'start', 'end+0.5', { alpha: 0.45 }),
        ic('reichstag', L.BER, 'start', 'end+0.5', { size: 70 }),
        lab('БЕРЛІН', [13.4, 53.3], 'start', 'end+0.5'),
        ln([L.BER, L.MER], 'розлітається', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 1.6 }),
        ic('coins', L.MER, 'меркерсі', 'end+0.5', { size: 70 }),
        ic('flag_us', [9.2, 51.3], 'меркерсі', 'end+0.5', { size: 56 }),
        lab('МЕРКЕРС', [10.1, 50.25], 'меркерсі', 'end+0.5', { color: GOLD }),
        ln([L.BER, [12.6, 50.4], L.MUN, L.MIT], 'мюнхена', 'end+0.5', { color: ROUTE, width: 8, dash: [16, 8], dur: 2.2 }),
        lab('МЮНХЕН', [12.6, 48.45], 'мюнхена', 'end+0.5', { size: 34 }),
        ic('moneybag', L.MIT, 'альпи', 'end+0.5', { size: 64 }),
        lab('МІТТЕНВАЛЬД', [9.9, 47.35], 'альпи', 'end+0.5', { color: GOLD }),
        fill(['380'], GREY, 'францензфесте', 'end+0.5', { alpha: 0.4 }),
        ic('swe_fortress', L.FRZ, 'францензфесте', 'end+0.5', { size: 62 }),
        lab('ФРАНЦЕНЗФЕСТЕ', [11.6, 46.35], 'францензфесте', 'end+0.5', { color: GOLD }),
        fill(['348'], GREY, 'угорське', 'end+0.5', { alpha: 0.4 }),
        ln([L.BUD, [17, 48.1], L.SPI], 'угорське', 'end+0.5', { color: ROUTE, width: 7, dash: [12, 7], dur: 1.8 }),
        ic('coins', L.SPI, 'угорське', 'end+0.5', { size: 62 }),
        lab('СПІТАЛЬ-АМ-ПІРН', [15.0, 47.2], 'угорське', 'end+0.5', { color: GOLD }),
        ic('red_flag', [14.3, 52.3], 'берліні', 'end+0.5', { size: 64 }),
        co('ЗОЛОТО РЕЙХУ РОЗЛІТАЄТЬСЯ', 'берліні', 'end+0.5'),
      ] },
  ];
};
