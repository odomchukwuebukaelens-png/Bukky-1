// Why America never declared war on the Ottoman Empire — maps.
// m1 The Ottoman Empire in 1914 and the American mission network.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { CON: [28.98, 41.01], SMY: [27.14, 38.42], SIV: [37.02, 39.75], HAR: [39.25, 38.70], VAN: [43.38, 38.50], ALE: [37.16, 36.20], BEI: [35.50, 33.89] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: o.rects ? 'region' : 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 46, bg: RED, y: 150, ...o });
  const OT = ['792', '760', '422', '376', '400', '368', '275'];
  return [
    { seg: 'm1', cam: [['start', 34.5, 37.5, 2300], ['constantinople', 29.5, 39.8, 1900, 2.2], ['sivas', 37.5, 38.6, 1900, 2.4], ['aleppo', 35.5, 36.0, 1900, 2.2], ['across', 35.5, 37.0, 2400, 2.4]],
      items: [
        yr('1914'),
        fill(OT, RED, 'start', 'end+0.5', { alpha: 0.35 }),
        mapt('OTTOMAN EMPIRE', [33.0, 39.2], 'start', 'constantinople', 40),
        lab('CONSTANTINOPLE', L.CON, 'constantinople', 'end+0.5', { color: BLUE }),
        co('ROBERT COLLEGE · AMERICAN COLLEGE FOR GIRLS', 'robert', 'smyrna', { bg: BLUE, size: 38 }),
        lab('SMYRNA', L.SMY, 'smyrna', 'end+0.5', { color: BLUE }),
        lab('SIVAS', L.SIV, 'sivas', 'end+0.5', { color: BLUE }),
        lab('HARPUT', L.HAR, 'harput', 'end+0.5', { color: BLUE }),
        lab('VAN', L.VAN, 'van', 'end+0.5', { color: BLUE }),
        co('AMERICAN SCHOOLS · CLINICS · ORPHANAGES', 'schools', 'aleppo', { bg: BLUE, size: 38 }),
        lab('ALEPPO', L.ALE, 'aleppo', 'end+0.5', { color: BLUE }),
        lab('BEIRUT', L.BEI, 'beirut', 'end+0.5', { color: BLUE }),
        co('AMERICANS ACROSS THE EMPIRE', 'across', 'end+0.5', { bg: GOLD, size: 42 }),
      ] },
  ];
};
