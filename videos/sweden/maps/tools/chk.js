global.window = {}; require('/home/user/Bukky-1/ep04-soviet-union/scenes4.js');
const TL = require('/home/user/Bukky-1/ep04-soviet-union/timeline.json');
const S = window.buildScenes({ C: { red: '#f00', yellow: '#ff0', gold: '#fc3' } });
const norm = w => w.toLowerCase().replace(/[’]/g, "'").replace(/[^a-z0-9'$%]/g, '');
const bad = new Set();
function chk(seg, spec) {
  if (spec === undefined || typeof spec === 'number') return;
  let m = /^(.*?)([+-][\d.]+)?$/.exec(spec), key = m[1]; if (key === 'start' || key === 'end') return;
  let nth = 1; const h = key.split('#'); if (h[1]) { key = h[0]; nth = +h[1]; }
  const sg = TL.segments.find(s => s.id === seg); const n = sg.words.filter(w => norm(w.w) === norm(key)).length;
  if (n < nth) bad.add(`${seg}: ${spec} (exact ${n})`);
}
for (const sc of S) { for (const c of sc.cam) chk(sc.seg, c[0]);
  for (const it of sc.items) { chk(sc.seg, it.at); if (it.until !== undefined) chk(it.untilSeg || sc.seg, it.until);
    for (const k of ['pathAt', 'dead', 'fire', 'ringAt']) if (it[k] !== undefined) chk(sc.seg, it[k]);
    (it.moves || []).forEach(m => chk(sc.seg, m[0])); (it.loss || []).forEach(m => chk(sc.seg, m[0])); if (it.rout) chk(sc.seg, it.rout);
    (it.swap || []).forEach(m => chk(sc.seg, m[0])); (it.list || []).forEach(b => chk(sc.seg, b.at)); (it.times || []).forEach(b => chk(sc.seg, b)); } }
console.log([...bad].join('\n') || 'ALL OK');
function A(seg, spec) {
  const Sg = TL.segments.find(s => s.id === seg); if (typeof spec === 'number') return Sg.start + spec;
  let m = /^(.*?)([+-][\d.]+)?$/.exec(spec), key = m[1], off = m[2] ? +m[2] : 0;
  if (key === 'start') return Sg.start + off; if (key === 'end') return Sg.end + off;
  let nth = 1; const h = key.split('#'); if (h[1]) { key = h[0]; nth = +h[1]; } let c = 0;
  for (const w of Sg.words) if (norm(w.w) === norm(key) && ++c === nth) return w.t0 + off; return NaN;
}
for (const sc of S) for (const it of sc.items) { const t0 = A(sc.seg, it.at), t1 = A(it.untilSeg || sc.seg, it.until === undefined ? 'end+0.5' : it.until); if (!(t1 - t0 > 0.6)) console.log('SHORT', sc.seg, it.type, it.img || it.text || it.label || '', it.at, it.until, (t1 - t0).toFixed(2)); }
