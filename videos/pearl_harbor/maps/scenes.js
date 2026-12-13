// Why Japan attacked Pearl Harbor — maps.
// m1 1894–98 (Taiwan, Liaodong, Port Arthur), m1c 1910–19 (Korea, German Pacific colonies), m2 Manchuria 1931,
// m2b China 1939, m3 oil from California, m4 the southern resources + northern Indochina 1940, m4b southern Indochina 1941,
// m5 Nagumo's route, m6 Oahu radar 7:02, m7 the attacks of 7–8 December 1941.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { TOK: [139.7, 35.7], YOK: [139.64, 35.44], SEOUL: [126.98, 37.57], PA: [121.25, 38.81], TPE: [121.5, 25.05],
              MUK: [123.43, 41.8], BJ: [116.4, 39.9], SH: [121.47, 31.23], NJ: [118.8, 32.06], CQ: [106.55, 29.56], WH: [114.3, 30.6],
              LA: [-118.2, 33.8], SF: [-122.4, 37.8], OAHU: [-157.95, 21.4], SAI: [106.7, 10.8], HAN: [105.85, 21.03], SIN: [103.82, 1.35],
              MNL: [120.98, 14.6], BALI: [116.83, -1.27], PAL: [104.75, -2.98], HIT: [147.7, 45.1], KOTA: [102.25, 6.13],
              HK: [114.17, 22.3], GUAM: [144.79, 13.44], WAKE: [166.61, 19.28], CLARK: [120.55, 15.18], SING: [100.6, 7.2] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const reg = (ids, poly, color, at, until, alpha = 0.6) => ({ type: 'region', ids, poly, color, alpha, at, until });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.15, width: 9, color: '#e04a3a', ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  const LIAO = [[121.0, 38.6], [121.9, 38.7], [122.6, 39.4], [123.4, 40.1], [122.9, 40.9], [122.0, 40.8], [121.3, 40.1], [121.0, 39.3]];
  const MANCHU = [[119.5, 53.3], [126, 53], [131, 48], [134.7, 48.3], [131, 43], [130, 42.4], [128, 41.5], [124.3, 39.9], [121, 40.8],
                  [119, 41], [117.5, 42.5], [117.8, 44], [115.5, 45.5], [119, 47.3], [115.7, 47.8], [117.8, 49.5]];
  const CHINA39 = [[114, 41], [119, 41], [122, 40], [121.5, 37], [119.5, 35], [121.5, 31.5], [122, 30], [120, 28], [118, 25.5], [116, 23],
                   [114, 22.3], [112.8, 22.8], [113.5, 24], [114, 29], [112, 30.3], [113.6, 31.2], [111, 32], [110.5, 35], [111.5, 37], [112, 39.5]];
  const NVIET = [[102, 23.5], [108.5, 23.5], [108.5, 17], [106, 17], [104, 18.5], [102, 21]];
  const ROUTE = [L.HIT, [160, 43.5], [175, 42.5], [-165, 41], [-158, 31], [-158, 26.5]];
  return [
    // m1 — 1894–1898: Taiwan and Liaodong won, Liaodong given back, Russia takes Port Arthur
    { seg: 'm1', cam: [['start', 126, 34, 1900], ['liaodong', 123, 37, 2300, 2.4], ['russia', 125, 38, 2000, 2.2]],
      items: [
        yr('1894–1898'),
        fill(['392'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        fill(['156'], GREY, 'start', 'end+0.5', { alpha: 0.35 }),
        mapt('JAPAN', [138.5, 37.2], 'start', 'end+0.5', 40), mapt('CHINA', [112, 33], 'start', 'end+0.5', 44),
        fill(['408', '410'], BLUE, 'korea', 'end+0.5', { alpha: 0.4 }), lab('KOREA', [127.6, 38.6], 'korea', 'end+0.5'),
        arr([131.5, 34.2], [127.3, 37.0], 'war', 'won', { bend: 0.1 }),
        fill(['158'], RED, 'taiwan', 'end+0.5', { alpha: 0.65 }), lab('TAIWAN', [121, 23.3], 'taiwan', 'end+0.5', { color: RED }),
        reg(['156'], LIAO, RED, 'liaodong', 'back', 0.7), lab('LIAODONG', [122.4, 41.3], 'liaodong', 'back', { color: RED }),
        co('JAPAN\'S FIRST COLONIES', 'imperial', 'lasted', { bg: RED }),
        ic('flag_ru_imperial', [128, 44.5], 'russia', 'end+0.5', { size: 70 }),
        co('RUSSIA · FRANCE · GERMANY: "GIVE IT BACK"', 'russia', 'refuse', { bg: GREY }),
        reg(['156'], LIAO, BLUE, 'arthur', 'end+0.5', 0.7), lab('PORT ARTHUR', [120.6, 38.5], 'arthur', 'end+0.5', { color: BLUE }),
        ic('warship', [121.9, 38.2], 'arthur', 'end+0.5', { size: 64 }),
        co('RUSSIAN NAVAL BASE · 1898', 'forgot', 'end+0.5', { bg: BLUE }),
      ] },
    // m1c — 1910–1919: Korea annexed, Germany's colonies in China and the Pacific taken
    { seg: 'm1c', cam: [['start', 128, 37, 1900], ['germany', 142, 22, 1000, 2.6]],
      items: [
        yr('1910–1919'),
        fill(['392', '158'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        fill(['408', '410'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        lab('KOREA · ANNEXED 1910', [127.8, 39.6], 'start', 'end+0.5', { color: RED }),
        lab('QINGDAO', [120.4, 35.6], 'germany', 'end+0.5', { color: RED }), ic('ger_ww1', [117.5, 36.4], 'germany', 'end+0.5', { size: 60 }),
        lab('MARIANA IS.', [145.7, 17.5], 'pacific', 'end+0.5', { color: RED }), lab('CAROLINE IS.', [151, 7.2], 'pacific', 'end+0.5', { color: RED }),
        lab('MARSHALL IS.', [168.5, 9.5], 'pacific', 'end+0.5', { color: RED }),
        ln([[143.5, 21], [147, 12.5], [158, 4.5], [170, 4.5], [172.5, 12.5], [160, 11], [146, 21]], 'pacific', 'end+0.5', { color: '#e04a3a', width: 5, dash: [10, 8], dur: 2.5 }),
        co('GERMAN COLONIES → JAPAN', 'pacific', 'paris'),
        co('ONE OF THE "BIG FIVE" · PARIS 1919', 'paris', 'end+0.5', { bg: GOLD }),
      ] },
    // m2 — September 1931 – February 1932: the Kwantung Army takes Manchuria
    { seg: 'm2', cam: [['start', 123.5, 41.5, 3600], ['manchuria', 124, 44, 1700, 2.6]],
      items: [
        yr('1931–1932'),
        fill(['392', '158', '408', '410'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        ic('bomb', L.MUK, 'start', 'tokyo', { size: 64 }), lab('MUKDEN', [123.43, 42.25], 'start', 'end+0.5'),
        ic('jap_inf', [121.6, 40.6], 'kwantung', 'end+0.5', { size: 76 }),
        lab('TOKYO', [139.7, 36.3], 'tokyo', 'end+0.5'), ic('treaty', [140.4, 35.0], 'tokyo', 'ignored', { size: 60 }),
        co('THE ARMY IGNORES TOKYO', 'ignored', 'manchuria'),
        reg(['156'], MANCHU, RED, 'manchuria', 'end+0.5', 0.55),
        mapt('MANCHURIA', [125.5, 46.5], 'manchuria', 'end+0.5', 40),
        arr(L.MUK, [126.6, 45.75], 'five', 'end+0.5'), arr(L.MUK, [122.0, 46.2], 'five', 'end+0.5'),
        co('LARGER THAN FRANCE + GERMANY', 'france', 'end+0.5'),
      ] },
    // m2b — 1939: Japan holds the coast and the cities; Chiang retreats to Chongqing
    { seg: 'm2b', cam: [['start', 115, 32, 1700], ['interior', 112, 31, 1600, 2.4]],
      items: [
        yr('1939'),
        fill(['392', '158', '408', '410'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        reg(['156'], MANCHU, RED, 'start', 'end+0.5', 0.55),
        reg(['156'], CHINA39, RED, 'coast', 'end+0.5', 0.5),
        lab('BEIJING', [116.4, 40.35], 'cities', 'end+0.5'), lab('SHANGHAI', [121.47, 30.8], 'cities', 'end+0.5'),
        lab('NANJING', [118.8, 32.5], 'cities', 'end+0.5'), lab('WUHAN', [114.3, 31.05], 'cities', 'end+0.5'),
        ic('chinese_gate', L.CQ, 'chiang', 'end+0.5', { size: 70 }), lab('CHONGQING', [106.55, 28.6], 'chiang', 'end+0.5', { color: GOLD }),
        arr([112.5, 31.0], [107.8, 29.8], 'retreated', 'end+0.5', { color: GOLD }),
        co('JAPAN HOLDS THE COAST — NOT CHINA', 'coast', 'hundreds'),
        co('HUNDREDS OF THOUSANDS OF TROOPS TIED DOWN', 'hundreds', 'end+0.5'),
      ] },
    // m3 — oil: California → Japan, about 80% of Japan's oil imports
    { seg: 'm3', cam: [['start', 150, 34, 1700], ['united', -170, 36, 1000, 2.6]],
      items: [
        yr('LATE 1930s'),
        fill(['392'], RED, 'start', 'end+0.5', { alpha: 0.6 }), mapt('JAPAN', [137, 39.5], 'start', 'end+0.5', 40),
        ic('oil_barrel', [141.8, 33.5], 'fraction', 'united', { size: 66 }),
        co('JAPAN\'S OWN OIL: A TINY FRACTION', 'fraction', 'united', { bg: GREY }),
        fill(['840'], BLUE, 'united', 'end+0.5', { alpha: 0.45 }), mapt('UNITED STATES', [-112, 40.5], 'united', 'end+0.5', 38),
        ic('pumpjack', [-119.0, 35.4], 'california', 'end+0.5', { size: 80 }), lab('CALIFORNIA', [-120.5, 33.0], 'california', 'end+0.5', { color: BLUE }),
        ln([L.LA, [-150, 38], [-178, 40.5], [160, 38.5], L.YOK], 'united', 'end+0.5', { color: '#e8c547', width: 9, dash: [18, 9], dur: 3 }),
        ic('cargo_ship', [-170, 40.6], 'eighty', 'end+0.5', { size: 74 }),
        co('≈ 80% OF JAPAN\'S OIL IMPORTS', 'eighty', 'bombers', { bg: GOLD }),
        co('JAPANESE BOMBERS, AMERICAN FUEL', 'bombers', 'end+0.5'),
      ] },
    // m4 — the southern resource area; September 1940 northern Indochina; scrap-iron embargo
    { seg: 'm4', cam: [['start', 115, 6, 1250], ['september', 108, 17, 1700, 2.4]],
      items: [
        yr('1940'),
        fill(['392', '158', '408', '410'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        reg(['156'], CHINA39, RED, 'start', 'end+0.5', 0.4), reg(['156'], MANCHU, RED, 'start', 'end+0.5', 0.4),
        fill(['360'], GOLD, 'start', 'end+0.5', { alpha: 0.6 }), mapt('DUTCH EAST INDIES', [113, -4.6], 'start', 'end+0.5', 36),
        ic('pumpjack', L.BALI, 'borneo', 'end+0.5', { size: 70 }), lab('BORNEO', [114.5, 1.2], 'borneo', 'end+0.5', { color: GOLD }),
        ic('pumpjack', L.PAL, 'sumatra', 'end+0.5', { size: 70 }), lab('SUMATRA', [101.5, 0.6], 'sumatra', 'end+0.5', { color: GOLD }),
        co('OIL · RUBBER · TIN · BAUXITE', 'oil', 'tokyo', { bg: GOLD }),
        fill(['458', '104'], BLUE, 'colonies', 'end+0.5', { alpha: 0.4 }), fill(['704', '418', '116'], GREY, 'colonies', 'end+0.5', { alpha: 0.5 }),
        fill(['608'], '#2f6a8f', 'colonies', 'end+0.5', { alpha: 0.4 }),
        co('"DON\'T MISS THE BUS"', 'bus', 'september'),
        reg(['704'], NVIET, RED, 'northern', 'end+0.5', 0.65), lab('HANOI', [105.85, 21.5], 'northern', 'end+0.5', { color: RED }),
        arr([108.6, 22.9], [105.9, 21.3], 'northern', 'end+0.5'),
        co('NORTHERN INDOCHINA · SEPT 1940', 'northern', 'scrap'),
        co('USA: NO MORE SCRAP IRON OR STEEL', 'scrap', 'end+0.5', { bg: BLUE }),
      ] },
    // m4b — July 1941: southern Indochina; bomber reach from Saigon
    { seg: 'm4b', cam: [['start', 108, 14, 1700], ['saigon', 110, 8, 1300, 2.4]],
      items: [
        yr('JULY 1941'),
        fill(['392', '158'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        reg(['704'], NVIET, RED, 'start', 'end+0.5', 0.6),
        fill(['360'], GOLD, 'start', 'end+0.5', { alpha: 0.5 }), fill(['458'], BLUE, 'start', 'end+0.5', { alpha: 0.4 }),
        fill(['608'], '#2f6a8f', 'start', 'end+0.5', { alpha: 0.4 }),
        fill(['704', '418', '116'], RED, 'southern', 'end+0.5', { alpha: 0.6 }),
        ic('jap_inf', [107.4, 12.2], 'southern', 'end+0.5', { size: 70 }),
        lab('SAIGON', [106.7, 10.25], 'saigon', 'end+0.5', { color: RED }),
        arr(L.SAI, [102.4, 5.6], 'malaya', 'end+0.5'), lab('MALAYA', [101.8, 4.3], 'malaya', 'end+0.5', { color: BLUE }),
        arr(L.SAI, [103.9, 1.7], 'singapore', 'end+0.5'), lab('SINGAPORE', [103.82, 0.7], 'singapore', 'end+0.5', { color: BLUE }),
        arr(L.SAI, [112.5, 0.5], 'indies', 'end+0.5'), arr(L.SAI, [120.6, 14.3], 'philippines', 'end+0.5'),
        lab('MANILA', [120.98, 15.2], 'philippines', 'end+0.5'),
        co('WITHIN BOMBER RANGE', 'malaya', 'clearest'),
        co('THE MOVE SOUTH HAS BEGUN', 'clearest', 'end+0.5'),
      ] },
    // m5 — 26 November – 7 December 1941: Nagumo's route across the northern Pacific
    { seg: 'm5', cam: [['start', 160, 40, 1300], ['nagumo', -178, 35, 1000, 3]],
      items: [
        yr('26 NOV – 7 DEC 1941'),
        fill(['392'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        lab('HITOKAPPU BAY', [149.5, 46.4], 'start', 'end+0.5', { color: RED }),
        ln(ROUTE, 'east', 'end+0.5', { color: '#e04a3a', width: 8, dash: [16, 9], dur: 6 }),
        ic('carrier', [175, 42.5], 'pacific', 'end+0.5', { size: 84 }),
        co('RADIO SILENCE', 'silence', 'fake', { bg: GREY }),
        ic('radar_dome', [139.0, 33.2], 'fake', 'nagumo', { size: 60 }),
        co('FAKE RADIO TRAFFIC FROM JAPAN', 'fake', 'nagumo', { bg: GREY }),
        lab('HAWAII', [-156.5, 22.8], 'nagumo', 'end+0.5', { color: BLUE }), ic('flag_us', [-155.3, 19.5], 'nagumo', 'end+0.5', { size: 54 }),
        co('IF DISCOVERED — TURN BACK', 'point', 'end+0.5'),
      ] },
    // m6 — Oahu, 7:02 a.m.: Opana radar sees the incoming first wave
    { seg: 'm6', cam: [['start', -157.98, 21.5, 52000], ['echo', -158.0, 21.62, 60000, 2.4], ['tyler', -157.95, 21.48, 52000, 2.2]],
      items: [
        yr('7 DECEMBER 1941 · 7:02 AM'),
        lab('PEARL HARBOR', [-157.97, 21.33], 'start', 'end+0.5', { color: '#fff' }),
        ic('battleship', [-157.955, 21.37], 'start', 'end+0.5', { size: 64 }),
        ic('radar_dome', [-157.95, 21.68], 'radar', 'end+0.5', { size: 72 }), lab('OPANA POINT', [-157.95, 21.74], 'opana', 'end+0.5', { color: '#e8c547' }),
        arr([-158.1, 22.25], [-158.0, 21.8], 'echo', 'end+0.5', { width: 12 }),
        co('THE LARGEST ECHO THEY HAD EVER SEEN', 'echo', 'information'),
        ic('radar_dome', [-157.88, 21.35], 'information', 'end+0.5', { size: 54 }), lab('FORT SHAFTER', [-157.86, 21.3], 'information', 'end+0.5'),
        ln([[-157.95, 21.68], [-157.88, 21.35]], 'information', 'end+0.5', { color: '#fff', width: 4, dash: [8, 6], dur: 1.5 }),
        arr([-157.6, 22.0], [-157.85, 21.55], 'california', 'end+0.5', { color: '#7fb2e0', width: 7 }),
        co('B-17s EXPECTED FROM CALIFORNIA', 'california', 'worry', { bg: BLUE }),
        co('"DON\'T WORRY ABOUT IT"', 'worry', 'end+0.5'),
      ] },
    // m7 — 7–8 December 1941: Malaya, Pearl Harbor, the Philippines, Hong Kong, Guam, Wake, Thailand
    { seg: 'm7', cam: [['start', 150, 18, 650], ['philippines', 135, 15, 800, 2.6]],
      items: [
        yr('7–8 DECEMBER 1941'),
        fill(['392', '158', '408', '410'], RED, 'start', 'end+0.5', { alpha: 0.6 }),
        reg(['156'], MANCHU, RED, 'start', 'end+0.5', 0.45), reg(['156'], CHINA39, RED, 'start', 'end+0.5', 0.45),
        fill(['704', '418', '116'], RED, 'start', 'end+0.5', { alpha: 0.45 }),
        ic('bomb', L.OAHU, 'pearl', 'end+0.5', { size: 70 }), lab('PEARL HARBOR', [-157.95, 23.4], 'pearl', 'end+0.5', { color: RED }),
        ic('bomb', L.KOTA, 'kota', 'end+0.5', { size: 64 }), lab('KOTA BHARU', [102.25, 8.0], 'kota', 'end+0.5', { color: RED }),
        co('MALAYA: OVER AN HOUR EARLIER', 'kota', 'day'),
        ic('bomb', L.CLARK, 'philippines', 'end+0.5', { size: 64 }), lab('PHILIPPINES', [122.5, 13.0], 'philippines', 'end+0.5'),
        ic('bomb', L.HK, 'hong', 'end+0.5', { size: 60 }), lab('HONG KONG', [114.17, 24.0], 'hong', 'end+0.5'),
        ic('bomb', L.GUAM, 'guam', 'end+0.5', { size: 60 }), lab('GUAM', [144.79, 15.2], 'guam', 'end+0.5'),
        ic('bomb', L.WAKE, 'wake', 'end+0.5', { size: 60 }), lab('WAKE', [166.61, 21.0], 'wake', 'end+0.5'),
        ic('bomb', L.SING, 'thailand', 'end+0.5', { size: 60 }), lab('THAILAND', [100.0, 13.8], 'thailand', 'end+0.5'),
        co('MACARTHUR\'S PLANES CAUGHT ON THE GROUND', 'macarthur', 'end+0.5'),
      ] },
  ];
};
