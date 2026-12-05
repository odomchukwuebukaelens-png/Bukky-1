// «Чому Америка не скинула атомну бомбу на СРСР» — 4 short map sequences, only where geography explains the story.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { BER: [13.40, 52.52], HAM: [9.99, 53.55], HAN: [9.73, 52.37], FRA: [8.68, 50.11], HELM: [11.0, 52.22], MOS: [37.62, 55.75], LEN: [30.31, 59.94],
    GOR: [44.0, 56.33], KUI: [50.1, 53.2], SVE: [60.6, 56.84], CHE: [61.4, 55.16], MAG: [59.0, 53.4], BAKU: [49.87, 40.41], KAZ: [49.1, 55.8], SAR: [46.0, 51.53],
    UKB: [-1.2, 52.2], EGY: [32.3, 30.5], OKI: [127.8, 26.4], SEMI: [78.0, 50.4], MOSC: [37.62, 55.75], MISAWA: [141.4, 40.7], EIEL: [212.9, 64.7],
    PERV: [30.85, 48.05], KHM: [26.98, 49.42], PRY: [32.39, 50.59], UZYN: [30.41, 49.83], KYIV: [30.52, 50.45], PAR: [2.35, 48.86], CHAN: [1.5, 50.6], PYR: [-0.5, 42.7] };
  const SU = '#c0392b', US = '#2c5aa0', UK = '#1f4e8f', GOLD = '#d4a017', UA = '#f1c40f', UAB = '#1f5fbf';
  const USSR = ['643', '804', '112', '398', '233', '428', '440', '498', '268', '051', '031', '860', '795', '417', '762'];
  const SOVZONE = { ids: ['276'], poly: [[10.75, 54.4], [10.6, 53.45], [11.25, 53.1], [10.75, 52.6], [10.55, 51.95], [9.95, 51.4], [10.2, 50.55], [11.9, 50.3], [12.3, 50.15], [15.2, 50.9], [15.2, 54.4]] };
  const WESTZ = { ids: ['276'], poly: [[5.5, 55.2], [10.75, 54.4], [10.6, 53.45], [11.25, 53.1], [10.75, 52.6], [10.55, 51.95], [9.95, 51.4], [10.2, 50.55], [11.9, 50.3], [12.3, 50.15], [13.9, 48.5], [13.9, 47.0], [5.5, 47.0]] };
  const reg = (e, color, at, until, alpha = 0.8) => ({ type: 'region', ids: e.ids, poly: e.poly, color, alpha, at, until });
  const yr = (text, at, until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 78, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const num = (to, ll, at, until, o = {}) => ({ type: 'num', to, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const glow = (ids, at, until) => ({ type: 'glow', ids, at, until });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: '#c0392b', y: 150, ...o });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.18, width: 8, color: '#fff', ...o });
  const boom = (ll, times, until, o = {}) => ({ type: 'boom', ll, at: times[0], times, until, r: 46, ...o });
  const dots = (pts, at, until, o = {}) => ({ type: 'dots', pts, at, until, ...o });
  return [
    // m1 — Berlin: an island 160 km inside the Soviet zone; land routes cut, three air corridors left
    { seg: 'm1', cam: [['start', 14, 51.5, 1700], ['берлін', 12.0, 52.6, 3300, 2.2], ['перекрили', 11.4, 52.4, 2600, 2], ['москва', 12.6, 52.4, 2900, 2]],
      items: [
        yr('1948'),
        reg(WESTZ, US, 'чотири', 'end+0.5', 0.55), reg(SOVZONE, SU, 'радянська', 'end+0.5', 0.78),
        mapt('ЗАХІДНІ ЗОНИ', [8.6, 51.0], 'чотири', 'берлін', 40), mapt('РАДЯНСЬКА ЗОНА', [13.3, 51.2], 'радянська', 'end+0.5', 40),
        ic('brandenburg', L.BER, 'берлін', 'end+0.5', { size: 84 }), lab('БЕРЛІН', [13.4, 53.0], 'берлін', 'end+0.5', { color: SU }),
        ln([L.HELM, L.BER], 'шістдесят', 'сектори', { color: '#fff', width: 4, dash: [10, 8], dur: 1.2, label: '160 КМ', ly: -26 }),
        co('ОСТРІВ У РАДЯНСЬКОМУ МОРІ', 'островом', 'залізниця'),
        ln([L.HELM, L.BER], 'залізниця', 'end+0.5', { color: '#9aa', width: 6, dur: 1.0 }),
        ln([[10.2, 53.3], [11.6, 53.0], L.BER], 'автошляхи', 'end+0.5', { color: '#9aa', width: 6, dur: 1.0 }),
        ln([[10.3, 52.2], [11.6, 52.3], [12.6, 52.4], L.BER], 'канали', 'end+0.5', { color: '#5ec8ff', width: 5, dur: 1.0 }),
        { type: 'boom', ll: [11.3, 52.25], at: 'перекрили', times: ['перекрили', 'перекрили+0.4'], until: 'коридори', r: 40 },
        co('ЗАЛІЗНИЦЮ, ДОРОГИ, КАНАЛИ — ПЕРЕКРИТО', 'перекрили', 'коридори', { bg: '#7a1f1f' }),
        arr(L.HAM, L.BER, 'три', 'end+0.5', { color: '#5ec8ff', bend: 0.05, width: 7 }),
        arr(L.HAN, L.BER, 'три+0.3', 'end+0.5', { color: '#5ec8ff', bend: 0.02, width: 7 }),
        arr(L.FRA, L.BER, 'три+0.6', 'end+0.5', { color: '#5ec8ff', bend: -0.05, width: 7 }),
        lab('ГАМБУРГ', [9.99, 54.0], 'три', 'end+0.5'), lab('ГАННОВЕР', [9.3, 52.05], 'три', 'end+0.5'), lab('ФРАНКФУРТ', [8.68, 49.75], 'три', 'end+0.5'),
        lab('3 ПОВІТРЯНІ КОРИДОРИ · 32 КМ', [12.0, 50.7], 'коридори', 'москва', { color: US }),
        ic('c47', [11.4, 52.9], 'коридори', 'end+0.5', { size: 64 }),
        co('УЛЬТИМАТУМ', 'ультиматум', 'end+0.5'),
        ic('banknotes', [8.2, 50.6], 'марки', 'end+0.5', { size: 70 }),
      ] },
    // m2 — plan Halfmoon: 50 bombs, 20 cities, bases abroad; meanwhile Soviet armies roll west
    { seg: 'm2', cam: [['start', 48, 54, 520], ['британії', 25, 47, 380, 2.4], ['окінаві', 95, 40, 300, 2.4], ['рушили', 20, 50, 640, 2.4]],
      items: [
        yr('1948'),
        fill(USSR, SU, 'start', 'end+0.5', { alpha: 0.5 }),
        ic('bomb', [50, 61], "п'ятдесят", 'британії', { size: 90 }),
        num(50, [57, 61.3], "п'ятдесят", 'британії', { suffix: ' БОМБ', size: 44 }),
        dots([L.MOS, L.LEN, L.GOR, L.KUI, L.SVE, L.CHE, L.MAG, L.KAZ, L.SAR, L.BAKU], 'двадцяти', 'end+0.5', { color: '#ffd23f', r: 10, stagger: 0.1 }),
        lab('20 МІСТ', [52, 49.5], 'двадцяти', 'британії', { color: GOLD }),
        lab('МОСКВА', [37.6, 57.0], 'москва', 'end+0.5'), lab('ЛЕНІНГРАД', [30.3, 61.2], 'ленінград', 'end+0.5'),
        lab('ВОЛГА', [47.5, 54.5], 'волзі', 'британії'), lab('УРАЛ', [60.0, 58.3], 'уралі', 'британії'), lab('БАКУ', [49.9, 39.2], 'баку', 'end+0.5'),
        fill(['826'], UK, 'британії', 'end+0.5', { alpha: 0.85 }), glow(['826'], 'британії', 'єгипті'),
        fill(['818'], GOLD, 'єгипті', 'end+0.5', { alpha: 0.7 }), glow(['818'], 'єгипті', 'окінаві'),
        ic('us_cold', L.UKB, 'британії', 'end+0.5', { size: 60 }), ic('us_cold', L.EGY, 'єгипті', 'end+0.5', { size: 60 }), ic('us_cold', L.OKI, 'окінаві', 'end+0.5', { size: 60 }),
        lab('ОКІНАВА', [127.8, 24.4], 'окінаві', 'рушили'),
        arr(L.UKB, L.MOS, 'британії+0.6', 'end+0.5', { color: '#5ec8ff', dash: [14, 8], width: 6 }),
        arr(L.EGY, L.BAKU, 'єгипті+0.5', 'end+0.5', { color: '#5ec8ff', dash: [14, 8], width: 6 }),
        arr(L.OKI, [104, 52], 'окінаві+0.5', 'end+0.5', { color: '#5ec8ff', dash: [14, 8], width: 6, bend: -0.15 }),
        co('З США B-29 НЕ ДОЛІТАЛИ', 'долітали', 'рушили'),
        arr([24, 52], [8, 50.5], 'рушили', 'end+0.5', { color: SU, width: 12, bend: 0.08 }),
        arr([22, 48], [4, 46], 'рушили+0.3', 'end+0.5', { color: SU, width: 12, bend: -0.08 }),
        ic('sov_cold', [16, 51.5], 'рушили', 'end+0.5', { size: 80 }), ic('t34', [12, 48.5], 'рушили+0.4', 'end+0.5', { size: 70 }),
        lab('ЛА-МАНШ', [1.0, 51.3], 'ла', 'end+0.5', { color: SU }), lab('ПІРЕНЕЇ', [0.0, 42.0], 'піренеїв', 'end+0.5', { color: SU }),
        co('ЗАХІДНА ЄВРОПА — ЗА КІЛЬКА ТИЖНІВ', 'тижнів', 'end+0.5', { y: 960 }),
      ] },
    // m3 — the Soviet test site in Kazakhstan; the US weather plane that caught the fallout
    { seg: 'm3', cam: [['start', 62, 52, 620], ['казахстані', 74, 50, 900, 2.2], ['літак', 170, 52, 330, 2.6]],
      items: [
        yr('1949'),
        fill(USSR, SU, 'start', 'end+0.5', { alpha: 0.45 }),
        fill(['398'], '#e67e22', 'казахстані', 'end+0.5', { alpha: 0.8 }), glow(['398'], 'казахстані', 'москви'),
        mapt('КАЗАХСТАН', [67, 48], 'казахстані', 'літак', 44),
        ic('mushroom', L.SEMI, 'полігон', 'end+0.5', { size: 88 }), lab('СЕМИПАЛАТИНСЬКИЙ ПОЛІГОН', [78, 52.3], 'полігон', 'літак', { color: SU }),
        ic('kremlin', L.MOSC, 'москви', 'літак', { size: 70 }),
        ln([L.MOSC, L.SEMI], 'тисячі', 'людей', { color: '#fff', width: 4, dash: [10, 8], label: '≈ 2 500 КМ', ly: -24 }),
        dots([[79.5, 50.2], [80.3, 50.6], [77.2, 49.9], [79.0, 49.6], [76.7, 50.8]], 'людей', 'літак', { color: '#fff', r: 7 }),
        ic('radiation', [86, 50], 'питав', 'end+0.5', { size: 70 }),
        arr(L.SEMI, [135, 48], 'літак', 'end+0.5', { color: '#e67e22', width: 10, dash: [18, 10], bend: 0.1 }),
        lab('РАДІОАКТИВНА ХМАРА', [108, 53.5], 'літак', 'end+0.5', { color: '#e67e22' }),
        ln([L.MISAWA, [165, 52], L.EIEL], 'японії', 'end+0.5', { color: '#5ec8ff', width: 6, dur: 2.2 }),
        lab('ЯПОНІЯ', [139.5, 38.5], 'японії', 'end+0.5'), lab('АЛЯСКА', [210, 67], 'аляску', 'end+0.5'),
        ic('bomb', [168, 52.5], 'японії+0.8', 'end+0.5', { size: 74 }),
        co('ПРОБИ ПОВІТРЯ', 'проби', 'end+0.5'),
      ] },
    // m4 — Ukraine 1991: the third-largest nuclear arsenal
    { seg: 'm4', cam: [['start', 40, 52, 520], ['україни', 31.2, 48.8, 1700, 2.4], ['сто', 31.2, 49.0, 1500, 2]],
      items: [
        yr('1991'),
        fill(USSR, SU, 'start', 'розпався', { alpha: 0.55 }),
        fill(['643'], SU, 'розпався', 'end+0.5', { alpha: 0.35 }),
        fill(['804'], UAB, 'україни', 'end+0.5', { alpha: 0.85 }), glow(['804'], 'україни', 'ракетні'),
        mapt('УКРАЇНА', [31.5, 51.6], 'україни', 'end+0.5', 48),
        ic('icbm', L.PERV, 'первомайськом', 'end+0.5', { size: 80 }), lab('ПЕРВОМАЙСЬК', [30.85, 47.2], 'первомайськом', 'end+0.5', { color: UA }),
        ic('icbm', L.KHM, 'хмельницьким', 'end+0.5', { size: 80 }), lab('ХМЕЛЬНИЦЬКИЙ', [26.98, 48.6], 'хмельницьким', 'end+0.5', { color: UA }),
        ic('bomb', L.PRY, 'прилуках', 'end+0.5', { size: 74 }), lab('ПРИЛУКИ', [32.39, 51.35], 'прилуках', 'end+0.5', { color: UA }),
        ic('bomb', L.UZYN, 'узині', 'end+0.5', { size: 74 }), lab('УЗИН', [29.6, 49.4], 'узині', 'end+0.5', { color: UA }),
        num(176, [23.2, 51.5], 'сто', 'end+0.5', { suffix: ' МБР', size: 40 }),
        num(44, [23.2, 50.6], 'сорок', 'end+0.5', { suffix: ' БОМБАРДУВАЛЬНИКИ', size: 40 }),
        num(1900, [23.2, 49.7], 'тисячі', 'end+0.5', { prefix: '≈ ', suffix: ' БОЄГОЛОВОК', size: 40 }),
        co('ТРЕТІЙ ЯДЕРНИЙ АРСЕНАЛ СВІТУ', 'третій', 'end+0.5'),
      ] },
  ];
};
