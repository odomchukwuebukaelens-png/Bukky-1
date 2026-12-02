// EP04 "The Soviet Union on the Map: How It Rose and Why It Fell" — reference-style map documentary.
// Africa stays shadowed on the map (channel rule: no Africa focus).
window.HIDE_IDS = ['012','024','072','108','120','132','140','148','174','178','180','204','226','231','232','262','266','270','288','324','384','404','426','430','434','450','454','466','478','480','504','508','516','562','566','624','638','646','654','678','686','690','694','706','710','716','728','729','732','748','768','788','800','834','854','894'];
window.DIRECT_MOVES = true;
window.buildScenes = ({ C }) => {
  const L = { MOS: [37.62, 55.75], PET: [30.31, 59.94], BER: [13.4, 52.52], WAR: [21.01, 52.23], BREST: [23.7, 52.1], KYIV: [30.52, 50.45], MINSK: [27.56, 53.9],
    YEKAT: [60.6, 56.84], ARK: [40.54, 64.54], VLAD: [131.9, 43.12], SAMARA: [50.1, 53.2], MAGN: [59.0, 53.4], DNIEPRO: [35.1, 47.85], STG: [44.5, 48.7],
    KHAR: [36.23, 49.99], MAGADAN: [150.8, 59.56], BELOMOR: [34.8, 63.0], VORKUTA: [64.0, 67.5], MEXICO: [-99.13, 19.43], HEL: [24.94, 60.17], TAL: [24.75, 59.44],
    RIGA: [24.1, 56.95], VIL: [25.28, 54.69], CHIS: [28.86, 47.0], KURSK: [36.19, 51.73], MURM: [33.08, 68.97], TEH: [51.4, 35.7], BAKU: [49.87, 40.41],
    YALTA: [34.16, 44.5], TRIESTE: [13.77, 45.65], STETTIN: [14.55, 53.43], PRAGUE: [14.42, 50.08], BUDA: [19.04, 47.5], SEMI: [77.8, 50.4], DC: [-77.04, 38.9],
    NY: [-74.0, 40.7], BAIK: [63.3, 45.9], HAV: [-82.37, 23.13], FLA: [-81.5, 27.8], IZMIR: [27.14, 38.42], PY: [125.75, 39.03], SEOUL: [126.98, 37.57],
    YALU: [124.4, 40.1], HANOI: [105.85, 21.03], SAMOTLOR: [76.7, 61.1], URENGOY: [76.6, 66.0], KABUL: [69.17, 34.53], CHERN: [30.1, 51.39], FORSMARK: [18.17, 60.4],
    REYK: [-21.9, 64.15], TBI: [44.8, 41.7], KARA: [46.75, 39.8], YER: [44.5, 40.18], FOROS: [33.79, 44.39], VISKULI: [23.85, 52.6], LENINGRAD: [30.31, 59.94],
    TULA: [37.6, 54.2], ROSTOV: [39.7, 47.23], KALACH: [43.5, 48.68], WASH: [-77.04, 38.9], ODESSA: [30.73, 46.48], WASHL: [-77, 38.9], SIB: [90, 60], LONDON: [-0.12, 51.5],
    PARIS: [2.35, 48.86], ALMA: [76.9, 43.25], TASH: [69.24, 41.3] };
  const ID = { RU: '643', UA: '804', BY: '112', LT: '440', LV: '428', EE: '233', FI: '246', MD: '498', PL: '616', SE: '752', NO: '578', TR: '792',
    GE: '268', AM: '051', AZ: '031', KZ: '398', UZ: '860', TM: '795', KG: '417', TJ: '762', CN: '156', MN: '496', JP: '392', KP: '408', KR: '410', US: '840',
    FR: '250', UK: '826', DE: '276', AT: '040', CZ: '203', SK: '703', HU: '348', RO: '642', BG: '100', AL: '008', AF: '004', IR: '364', CU: '192', VN: '704',
    IT: '380', CA: '124', IS: '352', MX: '484', NL: '528', BE: '056', DK: '208', ES: '724', PT: '620', GR: '300', YU: ['191', '070', '688', '499', '807', '705', '-99'],
    LA: '418', KH: '116', IN: '356', PK: '586' };
  const RU = '#c0392b', RED = '#d1202a', WH = '#e8e8e8', DE = '#5d6d7e', PL = '#8e44ad', FI = '#2b6cff', US = '#2c5aa0', UKc = '#1f4e8f', CN = '#d4a017', GOLD = '#d4a017', BLUE = '#2c5aa0';
  const SU15 = [ID.RU, ID.UA, ID.BY, ID.LT, ID.LV, ID.EE, ID.MD, ID.GE, ID.AM, ID.AZ, ID.KZ, ID.UZ, ID.TM, ID.KG, ID.TJ];
  const SU1922_IDS = [ID.RU, ID.UA, ID.BY, ID.GE, ID.AM, ID.AZ, ID.KZ, ID.UZ, ID.TM, ID.KG, ID.TJ];
  // 1921 Riga border with Poland, 1920 border with Finland, Japan in south Sakhalin
  const SU1922_POLY = [[28.2, 56.2], [27.8, 57.3], [27.5, 58.0], [28.0, 59.0], [28.1, 59.6], [29.9, 60.15], [31.5, 62.9], [30.0, 64.0], [29.5, 66.0], [30.0, 67.6], [28.6, 69.0], [31.8, 69.7], [32.5, 72],
    [180, 82], [180, 50], [140.5, 50], [140.5, 30], [29.6, 30], [29.6, 45.5], [29.9, 46.6], [29.0, 47.6], [27.8, 48.4], [26.4, 48.6], [26.2, 49.5], [26.2, 50.3], [26.7, 50.9], [27.0, 51.5],
    [27.3, 52.2], [27.4, 53.0], [27.1, 53.7], [27.0, 54.4], [27.6, 55.0], [27.9, 55.6]];
  const SU1940_POLY = [[21.0, 55.2], [21.0, 57.8], [22.5, 59.7], [28.0, 60.4], [28.6, 61.1], [29.9, 61.6], [31.5, 62.9], [30.0, 64.0], [29.5, 66.0], [30.0, 67.6], [28.6, 69.0], [31.8, 69.7], [32.5, 72],
    [180, 82], [180, 50], [140.5, 50], [140.5, 30], [29.6, 30], [29.6, 44], [28.2, 45.4], [26.6, 48.3], [24.0, 49.0], [22.7, 49.1], [24.0, 50.5], [23.6, 51.5], [23.9, 53.0], [23.0, 54.3], [22.6, 55.0]];
  const SU1922 = [{ ids: SU1922_IDS, poly: SU1922_POLY }];
  const SU1940 = [{ ids: [...SU15], poly: SU1940_POLY }];
  const SU = [{ ids: SU15 }];
  const GDR = [[10.9, 54.1], [10.6, 53.4], [11.6, 53.0], [10.6, 52.0], [10.2, 51.0], [10.2, 50.5], [12.1, 50.3], [13, 50.6], [14.8, 50.9], [15.0, 51.2], [14.6, 52.6], [14.2, 53.9], [13, 54.8], [11, 54.6]];
  const RED_CORE = [[29.5, 60.5], [36, 62.5], [46, 61.5], [53, 58.5], [55, 55], [52, 52], [46, 50.5], [40, 50.2], [35, 51.5], [31, 53.5], [29, 56]];
  const emp = (ext, at, until, color = RED, alpha = 0.82, o = {}) => ext.map(e => ({ type: 'region', ids: e.ids, rects: e.rects, poly: e.poly, color, alpha, at, until, ...o }));
  const yr = (text, at, until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 78, ...o });
  const pt = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, frame: 'diamond', size: 92, color: '#7a1f2b', ...o });
  const un = (icon, ll, at, until, o = {}) => ({ type: 'units', icon, ll, at, until, rows: 2, cols: 5, gap: 38, size: 46, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const num = (to, ll, at, until, o = {}) => ({ type: 'num', to, ll, at, until, ...o });
  const dust = (ll, at, until, o = {}) => ({ type: 'dust', ll, at, until, r: 80, ...o });
  const fire = (ll, at, until, o = {}) => ({ type: 'fire', ll, at, until, size: 60, ...o });
  const boom = (ll, times, until, o = {}) => ({ type: 'boom', ll, at: times[0], times, until, r: 50, ...o });
  const vs = (a, b, at, until, o = {}) => ({ type: 'versus', a, b, at, until, ...o });
  const card = (img, name, sub, at, until, o = {}) => ({ type: 'card', img, name, sub, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids: [].concat(...ids.map(i => Array.isArray(i) ? i : [i])), color, at, until, ...o });
  const glow = (ids, at, until) => ({ type: 'glow', ids, at, until });
  const mapt = (text, ll, at, until, size = 40) => ({ type: 'maptext', text, ll, at, until, size });
  const grey = (at, until) => ({ type: 'grey', at, until });
  const mm = (ll, view, at, until, o = {}) => ({ type: 'minimap', ll, view, at, until, ...o });
  const badges = (list, at, until, o = {}) => ({ type: 'badges', list, at, until, ...o });
  const sq = (n, label, at, until, o = {}) => ({ type: 'squares', n, label, at, until, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: '#c0392b', y: 150, ...o });
  const crosses = (pts, at, until, step = 0.25) => pts.map((ll, i) => ic('grave_cross', ll, at + '+' + (i * step).toFixed(2), until, { size: 44 }));
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.18, width: 8, color: '#fff', ...o });
  const chart = (title, data, at, until, o = {}) => ({ type: 'chart', kind: 'bars', title, data, at, until, side: 'right', w: 560, h: 400, y: 260, ...o });
  const SOV = { color: '#9b1c1c' }, SUP = (img, ll, at, until, o = {}) => pt(img, ll, at, until, { color: '#9b1c1c', ...o });
  const FRONT41 = [[21.2, 55.3], [23.0, 54.3], [23.9, 53.0], [23.6, 51.5], [24.0, 50.5], [22.7, 49.0], [26.0, 48.0], [28.2, 46.5], [29.6, 45.4]];
  const FRONT_DEC41 = [[30.3, 59.7], [33.5, 59.4], [33.0, 57.5], [35.9, 56.9], [37.0, 56.1], [37.3, 55.4], [37.6, 54.2], [36.0, 52.5], [36.2, 51.8], [36.2, 50.0], [38.0, 48.0], [39.7, 47.2]];
  const FRONT_NOV42 = [[30.3, 59.7], [33.0, 58.5], [34.3, 56.3], [34.5, 55.0], [36.1, 52.9], [39.2, 51.7], [40.5, 50.0], [41.5, 49.3], [43.6, 49.1], [44.5, 48.7], [44.3, 46.3], [43.5, 44.0], [41.5, 43.6], [38.5, 44.6]];
  const FRONT_44 = [[28.0, 59.4], [28.0, 57.0], [30.0, 55.5], [31.0, 54.0], [30.5, 52.3], [26.5, 51.5], [25.0, 49.5], [26.5, 47.8], [29.5, 46.8], [30.0, 45.8]];
  const SPREAD = {};
  const spreadScene = sc => { const sp = SPREAD[sc.seg]; if (!sp) return sc; const [cx, cy, f, r] = sp;
    const T = ll => (Array.isArray(ll) && typeof ll[0] === 'number' && Math.abs(ll[0] - cx) < r && Math.abs(ll[1] - cy) < r) ? [cx + (ll[0] - cx) * f, cy + (ll[1] - cy) * f] : ll;
    for (const it of sc.items) { if (it.ll) it.ll = T(it.ll); if (it.path) it.path = it.path.map(T); if (it.pts) it.pts = it.pts.map(T); if (it.moves) it.moves = it.moves.map(([a, ll, d]) => [a, T(ll), d]); if (it.from) it.from = T(it.from); if (it.to) it.to = T(it.to); }
    return sc; };
  const WORLD = [70, 45, 290], EUROPE = [30, 52, 700];
  return [
