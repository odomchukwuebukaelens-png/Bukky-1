// «Справжня причина, чому Росія продала Аляску» — 4 map sequences, used only where geography explains the story.
window.HIDE_IDS = []; window.NO_SUBS = true;
window.buildScenes = ({ C }) => {
  const L = { PETRO: [158.65, 53.02], UNAL: [-166.5, 53.9], KODIAK: [-152.4, 57.8], SITKA: [-135.33, 57.05], OKH: [143.2, 59.36], YAK: [129.7, 62.0],
    IRK: [104.3, 52.3], KYA: [106.45, 50.35], SPB: [30.31, 59.94], CRIMEA: [34.1, 44.9], SEV: [33.52, 44.6], DEZH: [-169.65, 66.08], WALES: [-168.08, 65.6],
    BIGD: [-169.05, 65.78], LITD: [-168.93, 65.75], KYIV: [30.52, 50.45] };
  const RU = '#c0392b', US = '#2c5aa0', UK = '#1f4e8f', GOLD = '#d4a017', UA = '#f1c40f';
  const AK = { ids: ['840'], poly: [[-179.9, 51], [-129, 51], [-129, 72], [-179.9, 72]] };
  const reg = (e, color, at, until, alpha = 0.82) => ({ type: 'region', ids: e.ids, poly: e.poly, color, alpha, at, until });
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
  const chart = (title, data, at, until, o = {}) => ({ type: 'chart', kind: 'bars', title, data, at, until, side: 'right', w: 560, h: 400, y: 260, ...o });
  const boom = (ll, times, until, o = {}) => ({ type: 'boom', ll, at: times[0], times, until, r: 50, ...o });
  return [
    // m1 — what was sold: Alaska, its size, the price per km²
    { seg: 'm1', cam: [['start', 120, 58, 300], ['землю', 205, 63, 820, 2.2], ['україну', 75, 55, 250, 2.2], ['ціна', 208, 63, 900, 2]],
      items: [
        yr('1867'),
        fill(['643'], RU, 'start', 'end+0.5', { alpha: 0.55 }),
        reg(AK, RU, 'start', 'америці'), reg(AK, US, 'америці', 'end+0.5'), glow(['840'], 'америці', 'землю'),
        { type: 'glow', ids: AK.ids, poly: AK.poly, at: 'землю', until: 'аляску' },
        num(1.7, [-152, 60], 'півтора', 'україну', { prefix: '', suffix: ' МЛН КМ²', size: 46, dur: 1.4, fmt: v => v.toFixed(1).replace('.', ',') }),
        mapt('АЛЯСКА', [-152, 65], 'аляску', 'end+0.5', 52),
        fill(['804'], UA, 'україну', 'ціна', { alpha: 0.9 }), glow(['804'], 'україну', 'ціна'), mapt('УКРАЇНА', [31, 49], 'україну', 'ціна', 40),
        chart('ПЛОЩА, ТИС. КМ²', [['АЛЯСКА', 1718, US], ['УКРАЇНА', 604, UA]], 'втричі', 'ціна'),
        num(4.19, [-150, 60], "п'яти", 'end+0.5', { prefix: '$', suffix: ' ЗА КМ²', size: 50, dur: 1.4, fmt: v => v.toFixed(2).replace('.', ',') }),
        ic('coins', [-140, 58.5], 'доларів', 'end+0.5', { size: 90 }),
        co('ДЕШЕВШЕ ЗА НАЙГЛУХІШУ ЗЕМЛЮ В США', 'дешевше', 'end+0.5'),
      ] },
    // m2 — the fur route Kamchatka → Aleutians → Alaska → Okhotsk → Kyakhta → China
    { seg: 'm2', cam: [['start', 190, 57, 620], ['аляску', 200, 58, 700, 2], ['столицею', 224.7, 57.05, 2600, 2], ['охотська', 175, 58, 480, 2.2], ['кяхти', 135, 55, 430, 2.2]],
      items: [
        yr('1740-ті', 'start', 'павло'), yr('1799', 'павло', 'столицею'), yr('1808', 'столицею', 'охотська'), yr('1800-ті', 'охотська'),
        ic('furs', L.PETRO, 'камчатки', 'охотська', { size: 70 }), lab('КАМЧАТКА', [158, 56], 'камчатки', 'охотська'),
        ln([L.PETRO, [166, 55], [-176, 52], L.UNAL, L.KODIAK], 'алеутських', 'охотська', { color: '#ffd23f', width: 6, dash: [12, 8], dur: 2.2 }),
        lab('АЛЕУТСЬКІ ОСТРОВИ', [-175, 49.5], 'алеутських', 'павло'),
        ic('merchant', L.KODIAK, 'аляску', 'столицею'), reg(AK, RU, 'аляску', 'end+0.5', 0.6), mapt('АЛЯСКА', [-152, 64], 'аляску', 'столицею', 48),
        ic('crown', [-158, 62], 'павло', 'столицею', { size: 90 }), ic('treaty', [-148, 62], 'створив', 'столицею', { size: 90 }),
        lab('РОСІЙСЬКО-АМЕРИКАНСЬКА КОМПАНІЯ', [-153, 59.3], 'компанію', 'столицею', { color: RU }),
        co('МОНОПОЛІЯ', 'монополією', 'столицею'),
        ic('ostrog', L.SITKA, 'столицею', 'end+0.5', { size: 90 }), lab('НОВО-АРХАНГЕЛЬСЬК', [-135.3, 57.6], 'столицею', 'охотська', { color: RU }),
        lab('СЬОГОДНІ — СІТКА', [-135.3, 56.6], 'сітка', 'охотська'),
        arr(L.SITKA, L.OKH, 'океан', 'end+0.5', { color: GOLD, dash: [14, 8], bend: -0.12 }), ic('furs', L.OKH, 'охотська', 'end+0.5', { size: 70 }), lab('ОХОТСЬК', [143.2, 61], 'охотська', 'end+0.5'),
        ln([L.OKH, L.YAK, [118, 58], L.IRK, L.KYA], 'суходолом', 'end+0.5', { color: GOLD, width: 6, dash: [12, 8], dur: 2.5, label: 'ТИСЯЧІ КМ СУХОДОЛОМ' }),
        ic('wagon', [121, 59.5], 'суходолом', 'end+0.5'),
        fill(['156'], GOLD, 'китаєм', 'end+0.5', { alpha: 0.75 }), glow(['156'], 'китаєм', 'end+0.5'), mapt('КИТАЙ', [108, 40], 'китаєм', 'end+0.5', 48),
        ic('chinese_gate', L.KYA, 'кяхти', 'end+0.5', { size: 90 }), lab('КЯХТА', [106.5, 48.6], 'кяхти', 'end+0.5', { color: RU }),
        lab('ХУТРО → ЧАЙ І ШОВК', [112, 45.5], 'чай', 'end+0.5', { color: GOLD }),
      ] },
    // m4 — the Crimean War reaches the Pacific; British America next door
    { seg: 'm4', cam: [['start', 34, 46, 1500], ['ескадра', 100, 56, 330, 2.6], ['атакувала', 158.6, 53, 1500, 2], ['петербурзі', 95, 58, 300, 2.4], ['тихоокеанські', 190, 58, 520, 2], ['канада', 220, 58, 430, 2]],
      items: [
        yr('1854'),
        fill(['643'], RU, 'start', 'end+0.5', { alpha: 0.5 }), reg(AK, RU, 'start', 'end+0.5', 0.6),
        { type: 'glow', ids: ['804'], at: 'криму', until: 'ескадра' }, lab('КРИМ', [34.1, 46.3], 'криму', 'ескадра', { color: RU }), ic('cannon', L.SEV, 'кримська', 'ескадра'),
        ic('warship', [163, 50.5], 'ескадра', 'петербурзі'), ic('warship', [166, 51.5], 'ескадра+0.3', 'петербурзі', { size: 64 }),
        lab('БРИТАНІЯ + ФРАНЦІЯ', [166, 48.5], 'британсько', 'петербурзі', { color: UK }),
        ic('coastal_fort', L.PETRO, 'атакувала', 'тихоокеанські', { size: 90 }), lab('ПЕТРОПАВЛОВСЬК', [158.6, 54.8], 'атакувала', 'тихоокеанські'),
        boom(L.PETRO, ['атакувала+0.4', 'атакувала+0.9', 'атакувала+1.4'], 'відбили'),
        co('АТАКУ ВІДБИТО', 'відбили', 'петербурзі'),
        ic('winter_palace', L.SPB, 'петербурзі', 'тихоокеанські', { size: 90 }), lab('ПЕТЕРБУРГ', [30.3, 62], 'петербурзі', 'тихоокеанські'),
        arr(L.SPB, L.PETRO, 'зрозуміли', 'тихоокеанські', { color: '#ccc', dash: [14, 8], width: 6 }),
        { type: 'glow', ids: AK.ids, poly: AK.poly, at: 'тихоокеанські', until: 'канада' },
        co('МАЙЖЕ БЕЗЗАХИСНІ', 'беззахисні', 'поруч'),
        fill(['124'], UK, 'британські', 'end+0.5', { alpha: 0.85 }), glow(['124'], 'британські', 'канада'),
        mapt('БРИТАНСЬКА АМЕРИКА', [-108, 60], 'британські', 'end+0.5', 44), lab('СЬОГОДНІ — КАНАДА', [-108, 56.5], 'канада', 'end+0.5'),
        mapt('АЛЯСКА', [-152, 64], 'аляскою', 'end+0.5', 44),
        ic('battleship', [-138, 52], 'флот', 'end+0.5', { size: 90 }),
        arr([-128, 52], L.SITKA, 'забрати', 'end+0.5', { color: '#5ec8ff', bend: 0.25 }),
      ] },
    // m6 — Bering Strait, the Diomedes, the "ice curtain"
    { seg: 'm6', cam: [['start', 195, 62, 480], ['беринговій', 191, 65.8, 4200, 2.4], ['острови', 191.03, 65.77, 30000, 2.4], ['холодної', 196, 63, 650, 2.4]],
      items: [
        yr('1950-ті'),
        fill(['643'], RU, 'start', 'end+0.5', { alpha: 0.6 }), reg(AK, US, 'start', 'end+0.5', 0.7),
        mapt('АЛЯСКА', [-152, 64], 'аляска', 'беринговій', 48), mapt('РОСІЯ', [170, 66], 'російським', 'беринговій', 48),
        lab('БЕРИНГОВА ПРОТОКА', [-169, 67.2], 'беринговій', 'острови'),
        ln([L.DEZH, L.WALES], 'вісімдесят', 'острови', { color: '#ffd23f', width: 6, dash: [12, 8], label: '≈ 80 КМ' }),
        lab('ВЕЛИКИЙ ДІОМІД', [-169.15, 65.86], 'великий', 'холодної', { color: RU }), ic('flag_ru', [-169.1, 65.74], 'росії', 'холодної', { size: 56 }),
        lab('МАЛИЙ ДІОМІД', [-168.82, 65.69], 'малий', 'холодної', { color: US }), ic('flag_us', [-168.88, 65.8], 'америці', 'холодної', { size: 56 }),
        ln([L.BIGD, L.LITD], 'чотирьох', 'холодної', { color: '#ffd23f', width: 6, dash: [10, 7], label: '< 4 КМ' }),
        ln([[-168.97, 60], [-168.97, 63.5], [-168.97, 67.5], [-169.5, 71]], 'завісою', 'end+0.5', { color: '#5ec8ff', width: 8, dash: [14, 8], dur: 1.6 }),
        mapt('«КРИЖАНА ЗАВІСА»', [-169, 61], 'завісою', 'end+0.5', 46),
        ic('sov_cold', [176, 64.5], 'холодної', 'end+0.5'), ic('us_cold', [-160, 62], 'бази', 'end+0.5'),
        ic('watchtower', [-156, 66.5], 'радари', 'end+0.5'), ic('u2', [-150, 64], 'винищувачі', 'end+0.5', { size: 90 }),
      ] },
  ];
};
