// Why China hasn't invaded Taiwan — map.
// m1 The moat: the Taiwan Strait (~130 km at its narrowest), the mudflat west coast, the cliff east coast, the central mountains (Yushan 3,952 m).
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { TPE: [121.56, 25.04], XMN: [118.09, 24.48], KIN: [118.35, 24.45], FOC: [119.3, 26.08], PTN: [119.78, 25.5], HSZ: [120.97, 24.8], YUS: [120.96, 23.47], HUA: [121.62, 24.0] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', BROWN = '#8a5a2b';
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 46, bg: RED, y: 150, ...o });
  const CHN = ['156'], TWN = ['158'];
  const WEST = [[121.0, 25.0], [120.75, 24.6], [120.45, 24.15], [120.2, 23.6], [120.1, 23.1], [120.25, 22.6]];
  const EAST = [[121.9, 24.9], [121.85, 24.5], [121.65, 24.1], [121.5, 23.6], [121.3, 23.0]];
  const SPINE = [[121.6, 24.85], [121.3, 24.35], [121.05, 23.8], [120.95, 23.3], [120.85, 22.75], [120.8, 22.25]];
  return [
    { seg: 'm1', cam: [['start', 119.8, 24.4, 5200], ['narrowest', 120.3, 25.0, 8000, 2.4], ['western', 120.6, 24.0, 10500, 2.4], ['eastern', 121.4, 24.0, 10500, 2.2], ['middle', 121.0, 23.6, 9500, 2.4]],
      items: [
        fill(CHN, RED, 'start', 'end+0.5', { alpha: 0.28 }), mapt('CHINA', [117.6, 25.6], 'start', 'end+0.5', 48),
        fill(TWN, BLUE, 'start', 'end+0.5', { alpha: 0.32 }), mapt('TAIWAN', [121.0, 23.9], 'start', 'western', 46),
        lab('XIAMEN', L.XMN, 'start', 'end+0.5', { color: RED }), lab('KINMEN', L.KIN, 'start', 'narrowest', { color: BLUE }),
        lab('TAIPEI', L.TPE, 'start', 'end+0.5', { color: BLUE }), lab('FUZHOU', L.FOC, 'start', 'end+0.5', { color: RED }),
        mapt('TAIWAN STRAIT', [119.4, 23.4], 'start', 'narrowest', 36),
        ln([L.PTN, L.HSZ], 'narrowest', 'end+0.5', { color: '#ffd23f', width: 6, dash: [10, 6], dur: 1.2, label: '≈ 130 KM' }),
        co('ABOUT 130 KM AT ITS NARROWEST', 'narrowest', 'western', { bg: RED, size: 40 }),
        ln(WEST, 'western', 'end+0.5', { color: GOLD, width: 12, dur: 2.0, label: 'MUDFLATS' }),
        co('MUDFLATS AND SHALLOW WATER', 'western', 'eastern', { bg: GOLD, size: 40 }),
        ln(EAST, 'eastern', 'end+0.5', { color: '#e8e8e8', width: 10, dur: 1.8, label: 'CLIFFS' }),
        co('A WALL OF CLIFFS', 'eastern', 'middle', { bg: '#444', size: 40 }),
        ln(SPINE, 'middle', 'end+0.5', { color: BROWN, width: 14, dur: 2.2, label: 'CENTRAL MOUNTAINS' }),
        lab('YUSHAN 3,952 M', L.YUS, 'mountains', 'end+0.5', { color: BROWN }),
        co('HIGHER THAN ANY PEAK IN JAPAN', 'japan', 'end+0.5', { bg: BROWN, size: 40 }),
      ] },
  ];
};
