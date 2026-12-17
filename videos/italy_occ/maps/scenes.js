// Why Italy escaped Germany's fate — maps.
// m1 Italy in autumn 1943: the Kingdom of the South, Allied military government, German-occupied north under Salò.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { ROM: [12.5, 41.9], BRI: [17.94, 40.63], BAR: [16.87, 41.12], NAP: [14.25, 40.85], SALO: [10.52, 45.6], PAL: [13.36, 38.12] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79', GREY = '#5a5a5a';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: o.rects ? 'region' : 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 46, bg: RED, y: 150, ...o });
  const IT = ['380'];
  return [
    { seg: 'm1', cam: [['start', 12.6, 41.6, 2900], ['brindisi', 14.6, 40.8, 3000, 2.2], ['behind', 13.8, 40.2, 3000, 2.2], ['naples', 12.0, 43.0, 2900, 2.4]],
      items: [
        yr('AUTUMN 1943'),
        fill(IT, GREY, 'start', 'end+0.5', { alpha: 0.35 }),
        lab('ROME', L.ROM, 'start', 'end+0.5', { color: RED }),
        fill(IT, GOLD, 'brindisi', 'end+0.5', { alpha: 0.85, rects: [[15.9, 39.7, 19.0, 41.35]] }),
        lab('BRINDISI', [17.94, 40.35], 'brindisi', 'end+0.5', { color: GOLD }), lab('BARI', [16.87, 41.4], 'brindisi', 'end+0.5', { color: GOLD }),
        co('THE KINGDOM OF THE SOUTH', 'kingdom', 'behind', { bg: GOLD, size: 44 }),
        fill(IT, BLUE, 'behind', 'end+0.5', { alpha: 0.85, rects: [[6.0, 36.0, 15.9, 41.25]] }),
        mapt('ALLIED MILITARY GOVERNMENT', [14.6, 39.2], 'behind', 'end+0.5', 26),
        fill(IT, RED, 'naples', 'end+0.5', { alpha: 0.6, rects: [[6.0, 41.25, 19.0, 48.0]] }),
        lab('NAPLES', [14.25, 40.62], 'naples', 'end+0.5', { color: BLUE }),
        mapt('GERMAN-OCCUPIED', [11.3, 44.3], 'alps', 'end+0.5', 30),
        lab('SALÒ', [10.52, 45.85], 'mussolini', 'end+0.5', { color: RED }),
        co("MUSSOLINI'S PUPPET REPUBLIC", 'mussolini', 'end+0.5', { bg: RED, size: 42 }),
      ] },
  ];
};
