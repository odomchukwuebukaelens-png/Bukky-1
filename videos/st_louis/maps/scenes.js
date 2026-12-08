// «Сент-Луїс» 1939 — three maps: Hamburg→Havana; circling between Cuba and Florida; return to Antwerp.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { HAM: [9.99, 53.55], HAV: [-82.36, 23.14], MIA: [-80.19, 25.77], ANT: [4.4, 51.22], CHAN: [-2.5, 50.0], AZ: [-28, 38.5], FLS: [-79.6, 24.6] };
  const RED = '#7a1f1f', GOLD = '#9a7d0a', BLUE = '#1f4e79';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 84, ...o });
  const ln = (pts, at, until, o = {}) => ({ type: 'line', pts, at, until, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: RED, y: 150, ...o });
  const OUT = [L.HAM, [7.5, 54.2], [3.5, 52.3], [1.6, 51.1], L.CHAN, [-8, 48.5], L.AZ, [-55, 30], [-72, 25.5], [-78.5, 23.8], L.HAV];
  return [
    // m1 — Hamburg → English Channel → Atlantic → Havana
    { seg: 'm1', cam: [['start', 6, 52.5, 2600], ['ла-манш', -2, 50.5, 2200, 2.2], ['атлантику', -36, 38, 650, 2.6], ['гавани', -80, 24, 1500, 2.4], ['коло', -38, 38, 620, 2.4]],
      items: [
        yr('1939'),
        fill(['276'], RED, 'start', 'end+0.5', { alpha: 0.55 }), fill(['192'], GOLD, 'start', 'end+0.5', { alpha: 0.6 }), fill(['840'], BLUE, 'start', 'end+0.5', { alpha: 0.35 }),
        lab('ГАМБУРГ', [9.99, 54.1], 'start', 'end+0.5'), mapt('НІМЕЧЧИНА', [11, 51], 'start', 'атлантику', 40),
        ic('cargo_ship', [9.2, 54.0], 'start', 'атлантику', { size: 80 }),
        ln(OUT, 'гамбурга', 'end+0.5', { color: '#fff', width: 7, dash: [16, 8], dur: 7 }),
        lab('ЛА-МАНШ', [-1.5, 50.0], 'ла-манш', 'гавани', { color: BLUE }),
        mapt('АТЛАНТИЧНИЙ ОКЕАН', [-40, 33], 'атлантику', 'end+0.5', 40),
        co('≈ 2 ТИЖНІ · ≈ 9 000 КМ', 'тижні', 'гавани'),
        lab('ГАВАНА', [-82.36, 22.6], 'гавани', 'end+0.5'), mapt('КУБА', [-79, 21.7], 'гавани', 'end+0.5', 40), lab('США', [-84, 31], 'гавани', 'end+0.5'),
        ic('cargo_ship', [-79.5, 24.2], 'гавани', 'end+0.5', { size: 80 }),
        co('937 ПАСАЖИРІВ', 'борту', 'end+0.5', { bg: GOLD }),
      ] },
    // m2 — leaving Havana, circling between Cuba and Miami
    { seg: 'm2', cam: [['start', -81.5, 24.4, 5200], ['флориди', -80.6, 25.0, 6200, 2.4], ['кружляє', -81.2, 24.4, 5000, 2.2]],
      items: [
        yr('ЧЕРВЕНЬ 1939'),
        fill(['192'], GOLD, 'start', 'end+0.5', { alpha: 0.6 }), fill(['840'], BLUE, 'start', 'end+0.5', { alpha: 0.5 }),
        lab('ГАВАНА', [-82.36, 22.85], 'start', 'end+0.5'), lab('МАЯМІ', [-80.19, 26.1], 'start', 'end+0.5'), mapt('ФЛОРИДА', [-81.4, 27.2], 'start', 'end+0.5', 40), mapt('КУБА', [-80.3, 22.4], 'start', 'end+0.5', 40),
        ln([L.HAV, [-81.6, 23.6], [-80.6, 24.4], [-79.8, 25.3]], 'північ', 'end+0.5', { color: '#fff', width: 6, dash: [14, 8], dur: 3 }),
        ln([[-79.8, 25.3], [-79.4, 25.9], [-79.2, 25.2], [-79.8, 24.3], [-80.9, 24.0], [-81.6, 24.3], [-80.6, 24.9], [-79.8, 25.3]], 'кружляє', 'end+0.5', { color: '#e8c547', width: 6, dash: [10, 8], dur: 4 }),
        ic('cargo_ship', [-79.3, 25.0], 'флориди', 'end+0.5', { size: 80 }),
        co('ДОРОГУ ДО ПОРТУ ЗАКРИТО', 'кружляє', 'чекає'),
        co('ЧЕКАЄ НА ЗМІНУ РІШЕННЯ', 'чекає', 'end+0.5', { bg: GOLD }),
      ] },
    // m3 — back across the Atlantic to Antwerp
    { seg: 'm3', cam: [['start', -36, 38, 620], ['антверпена', 3.5, 51, 2600, 2.6], ['німеччини', 6.5, 51.5, 2300, 2.2]],
      items: [
        yr('17 ЧЕРВНЯ 1939'),
        fill(['276'], RED, 'start', 'end+0.5', { alpha: 0.55 }), fill(['056'], GOLD, 'start', 'end+0.5', { alpha: 0.5 }),
        ln(OUT, 'start', 'end+0.5', { color: '#fff', width: 5, dash: [10, 10], dur: 0.1, alpha: 0.4 }),
        ln([[-80, 25.5], [-72, 27], [-55, 32], [-28, 40], [-8, 48.8], [-2.5, 50.2], [1.6, 51.2], L.ANT], 'start', 'end+0.5', { color: '#e8c547', width: 7, dash: [16, 8], dur: 4 }),
        lab('АНТВЕРПЕН', [4.4, 50.8], 'антверпена', 'end+0.5'), lab('ГАМБУРГ', [9.99, 54.1], 'антверпена', 'end+0.5'),
        mapt('НІМЕЧЧИНА', [10.5, 51], 'антверпена', 'end+0.5', 40), mapt('БЕЛЬГІЯ', [4.6, 50.3], 'антверпена', 'end+0.5', 32),
        ic('cargo_ship', [3.2, 51.6], 'антверпена', 'end+0.5', { size: 80 }),
        co('П\'ЯТЬ ТИЖНІВ У МОРІ', 'тижнів', 'німеччини'),
        co('≈ 300 КМ ДО НІМЕЧЧИНИ', 'німеччини', 'end+0.5'),
      ] },
  ];
};
