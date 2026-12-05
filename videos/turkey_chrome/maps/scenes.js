// «Чому Гітлер так і не вторгся в Туреччину» — one map: spring 1941, Turkey between the Axis, the USSR and the British; chrome route; Ploiești.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { IST: [28.98, 41.01], ANK: [32.85, 39.93], ELZ: [39.22, 38.67], FET: [29.12, 36.62], PLO: [26.02, 44.94], BER: [13.4, 52.52], SOF: [23.32, 42.7] };
  const TR = '#d4a017', AX = '#1c1c1c', SU = '#c0392b', UK = '#2e6da4';
  const yr = (text, at = 'start', until = 'end+0.5') => ({ type: 'year', text, at, until });
  const ic = (img, ll, at, until, o = {}) => ({ type: 'icon', img, ll, at, until, size: 100, ...o });
  const lab = (text, ll, at, until, o = {}) => ({ type: 'lab', text, ll, at, until, ...o });
  const fill = (ids, color, at, until, o = {}) => ({ type: 'fill', ids, color, at, until, ...o });
  const glow = (ids, at, until) => ({ type: 'glow', ids, at, until });
  const mapt = (text, ll, at, until, size = 44) => ({ type: 'maptext', text, ll, at, until, size });
  const co = (text, at, until, o = {}) => ({ type: 'callout', text, at, until, size: 52, bg: '#7a1f1f', y: 150, ...o });
  const arr = (from, to, at, until, o = {}) => ({ type: 'arrow', from, to, at, until, bend: 0.12, width: 9, color: '#fff', ...o });
  const YUG = ['688', '191', '070', '807', '499', '705'];
  const USSR = ['643', '804', '112', '498', '268', '051', '031'];
  return [
    { seg: 'm1', cam: [['start', 29, 40.5, 2900], ['півночі', 35, 40.5, 2000, 2.2], ['хром', 34, 39.0, 2700, 2.2], ['залізницею', 25, 45, 1500, 2.4], ['румунія', 28, 42.5, 2700, 2.2]],
      items: [
        yr('1941'),
        fill(['792'], TR, 'start', 'end+0.5', { alpha: 0.8 }), glow(['792'], 'start', 'заході'),
        mapt('ТУРЕЧЧИНА', [35.8, 38.9], 'start', 'хром', 46),
        fill(['100'], AX, 'болгарія', 'end+0.5', { alpha: 0.85 }), glow(['100'], 'болгарія', 'окупована'),
        lab('БОЛГАРІЯ', [25.3, 42.9], 'болгарія', 'хром', { color: '#333' }),
        fill(['300', ...YUG, '008'], AX, 'окупована', 'end+0.5', { alpha: 0.75 }),
        lab('ГРЕЦІЯ', [22.0, 39.4], 'окупована', 'хром', { color: '#333' }),
        ic('ger_ww2', [25.6, 41.8], 'окупована+0.3', 'хром', { size: 104 }),
        ic('mosque_city', L.IST, 'стамбула', 'end+0.5', { size: 96 }), lab('СТАМБУЛ', [28.98, 42.0], 'стамбула', 'хром', { color: '#9a7d0a' }),
        co('≈ 200 КМ ДО СТАМБУЛА', 'двохсот', 'півночі'),
        fill(USSR, SU, 'півночі', 'end+0.5', { alpha: 0.45 }), glow(['643'], 'радянський', 'півдні'),
        lab('СРСР', [40.5, 45.2], 'радянський', 'хром', { color: '#7a1f1f' }), ic('kremlin', [37.5, 45.6], 'радянський', 'хром', { size: 92 }),
        fill(['760', '368', '196'], UK, 'півдні', 'end+0.5', { alpha: 0.55 }),
        lab('СИРІЯ', [38.5, 35.0], 'сирія', 'хром', { color: '#1f4e79' }), lab('ІРАК', [43.5, 33.2], 'ірак', 'хром', { color: '#1f4e79' }),
        lab('КІПР', [33.2, 34.6], 'кіпр', 'хром', { color: '#1f4e79' }), ic('brit_inf', [41.0, 34.0], 'британці', 'хром', { size: 100 }),
        co('ТУРЕЧЧИНА — У ЦЕНТРІ ВІЙНИ', 'центрі', 'хром', { bg: '#9a7d0a' }),
        ic('steelworks', L.ELZ, 'сході', 'end+0.5', { size: 96 }), lab('ХРОМ · ЕЛЯЗИГ', [39.22, 39.5], 'елязига', 'німеччини', { color: '#7a1f1f' }),
        ic('steelworks', L.FET, 'фетхіє', 'end+0.5', { size: 96 }), lab('ХРОМ · ФЕТХІЄ', [29.12, 35.8], 'фетхіє', 'німеччини', { color: '#7a1f1f' }),
        { type: 'line', pts: [L.ELZ, [36.0, 39.0], L.ANK, [30.5, 40.6], L.IST, [26.6, 41.7], L.SOF, [20.5, 44.8], [17.0, 48.0], L.BER], at: 'залізницею', until: 'end+0.5', color: TR, width: 8, dash: [14, 10], dur: 3 },
        ic('train', [27.8, 41.4], 'залізницею+0.6', 'end+0.5', { size: 96 }),
        ic('reichstag', L.BER, 'німеччини', 'end+0.5', { size: 96 }), lab('РЕЙХ', [13.4, 51.6], 'німеччини', 'end+0.5', { color: '#333' }),
        co('ПОНАД 1 000 КМ ЗАЛІЗНИЦЕЮ', 'тисяча', 'румунія'),
        fill(['642'], AX, 'румунія', 'end+0.5', { alpha: 0.6 }), glow(['642'], 'румунія', 'аеродромів'),
        ic('pumpjack', L.PLO, 'плоєшті', 'end+0.5', { size: 104 }), lab('ПЛОЄШТІ · НАФТА РЕЙХУ', [26.02, 45.8], 'плоєшті', 'end+0.5', { color: '#333' }),
        arr([29.5, 40.6], [26.3, 44.6], 'аеродромів', 'end+0.5', { color: UK, width: 10, bend: -0.1 }),
        co('КІЛЬКА СОТЕНЬ КМ ЛЬОТУ', 'сотень', 'end+0.5', { bg: '#1f4e79' }),
      ] },
  ];
};
