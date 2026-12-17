// Why North Korea hasn't invaded South Korea — map.
// m1 The DMZ across the peninsula; Pyongyang ~150 km north; Seoul ~50 km south of the line; the old invasion corridors.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { PYO: [125.75, 39.02], SEL: [126.98, 37.57], KAE: [126.55, 37.97], PMJ: [126.68, 37.96], CHW: [127.31, 38.15] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79';
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 42, bg: RED, y: 150, ...o });
  const PRK = ['408'], KOR = ['410'];
  const DMZ = [[126.1, 37.75], [126.45, 37.85], [126.7, 37.97], [127.0, 38.25], [127.4, 38.3], [127.9, 38.32], [128.15, 38.45], [128.37, 38.62]];
  return [
    { seg: 'm1', cam: [['start', 127.6, 38.2, 3600], ['demilitarized', 127.3, 38.1, 4200, 2.2], ['pyongyang', 126.4, 38.4, 5200, 2.2], ['seoul', 126.9, 37.8, 7600, 2.4], ['hills', 127.0, 37.95, 8200, 2.2]],
      items: [
        fill(PRK, RED, 'start', 'end+0.5', { alpha: 0.28 }), mapt('NORTH KOREA', [127.0, 40.3], 'start', 'seoul', 48),
        fill(KOR, BLUE, 'start', 'end+0.5', { alpha: 0.30 }), mapt('SOUTH KOREA', [128.0, 36.3], 'start', 'seoul', 48),
        ln(DMZ, 'demilitarized', 'end+0.5', { color: '#ffd23f', width: 10, dur: 2.0, label: 'DMZ' }),
        co('250 KM LONG · 4 KM WIDE', 'demilitarized', 'pyongyang', { bg: GOLD }),
        lab('PYONGYANG', L.PYO, 'pyongyang', 'end+0.5', { color: RED }),
        ln([L.PYO, [126.25, 38.45]], 'pyongyang', 'seoul', { color: RED, width: 5, dash: [10, 6], dur: 1.0, label: '≈ 150 KM' }),
        lab('SEOUL', L.SEL, 'seoul', 'end+0.5', { color: BLUE }),
        ln([L.SEL, L.PMJ], 'seoul', 'end+0.5', { color: '#ffffff', width: 6, dash: [10, 6], dur: 1.0, label: '≈ 50 KM' }),
        co('SEOUL: ABOUT 50 KM FROM THE BORDER', 'seoul', 'hills', { bg: BLUE }),
        lab('PANMUNJOM', L.PMJ, 'seoul', 'end+0.5', { color: GOLD }),
        { type: 'arrow', from: L.KAE, to: [126.85, 37.68], at: 'hills', until: 'end+0.5', bend: 0.1, width: 9, color: '#c0392b' },
        { type: 'arrow', from: L.CHW, to: [127.1, 37.72], at: 'hills', until: 'end+0.5', bend: 0.1, width: 9, color: '#c0392b' },
        co('THE INVASION ROUTES OF 1950', 'hills', 'end+0.5', { bg: RED }),
      ] },
  ];
};
