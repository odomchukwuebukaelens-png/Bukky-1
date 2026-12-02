// =====================================================================
//  fx2.js: reference-style devices for the map engine (engine2.html)
//  painted icons, portrait diamonds, troop formations, dust, fire, smoke,
//  versus cards, portrait cards, year pill, labels, drawn lines, time-zone
//  lines, minimap, squares bar, badges, grey-out.
// =====================================================================
const ICON = {};            // name -> HTMLImageElement (icons/<name>.png)
const hash = (i, s = 1) => { const r = Math.sin(i * 12.9898 + s * 78.233) * 43758.5453; return r - Math.floor(r); };

function loadIcons(names) {
  return Promise.all([...new Set(names)].filter(n => n && !ICON[n]).map(n => new Promise(res => {
    const im = new Image(); im.onload = () => { ICON[n] = im; res(); }; im.onerror = () => { console.log('ICON MISSING', n); res(); }; im.src = `icons/${n}.png`;
  })));
}

// ---- white label pill (black bold caps), like the reference ----
function label(x, y, text, k, { size = 22, dark = false, align = 'center', color = null } = {}) {
  if (k <= 0 || !text) return;
  size *= UI; ctx.save(); ctx.globalAlpha = clamp(k * 2); ctx.font = `${size}px MX`;
  const w = ctx.measureText(text).width + size * 0.8, h = size * 1.45, s = back(Math.min(1, k * 1.2));
  const x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  ctx.translate(x0 + w / 2, y); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 8 * UI; ctx.shadowOffsetY = 2 * UI;
  ctx.fillStyle = color || (dark ? 'rgba(12,12,14,0.92)' : '#fff'); ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 4 * UI); ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.fillStyle = dark || color ? '#fff' : '#111'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(text, 0, size * 0.06); ctx.restore();
}
// ---- year pill (top centre, always shows the latest year item) ----
function yearPill(text, k) {
  if (!text || k <= 0) return;
  const size = 44 * UI; ctx.save(); ctx.font = `${size}px MX`;
  const w = ctx.measureText(text).width + size * 1.1, h = size * 1.5, x = W / 2, y = (H > W ? 150 : 62) * UI;
  ctx.globalAlpha = clamp(k * 2); ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 14 * UI;
  ctx.fillStyle = 'rgba(14,14,16,0.92)'; ctx.beginPath(); ctx.roundRect(x - w / 2, y - h / 2, w, h, h / 2); ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 2 * UI; ctx.stroke();
  ctx.fillStyle = '#ffd23f'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, x, y + size * 0.05); ctx.restore();
}

// ---- generic painted icon on the map (buildings, objects, ships ...) ----
function iconPos(it, t, P) {
  if (it.path && it.pathAt !== undefined) {
    const pts = it.path.map(P); if (pts.some(p => !p)) return P(it.ll || it.path[0]);
    const u = ease(prog(t, it._pa, it._pa + (it.pathDur || 2.5)));
    const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const d = u * L[L.length - 1]; let i = 1; while (i < pts.length - 1 && L[i] < d) i++;
    const f = (d - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]);
    it._dir = pts[i][0] - pts[i - 1][0];
    return [lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)];
  }
  return it.ll ? P(it.ll) : [it.x * UI, it.y * UI];
}
function drawIconImg(im, x, y, h, { flip = false, alpha = 1, shadow = true } = {}) {
  const w = h * im.width / im.height; ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); if (flip) ctx.scale(-1, 1);
  if (shadow) { ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 10 * UI; ctx.shadowOffsetY = 4 * UI; }
  ctx.drawImage(im, -w / 2, -h / 2, w, h); ctx.restore();
}
function iconItem(it, t, P) {
  const k = prog(t, it.t0, it.t0 + 0.35), out = prog(t, it.t1 - 0.3, it.t1); if (k <= 0 || out >= 1) return;
  let name = it.img; if (it.swap) for (const [a, n] of it._swap) if (t >= a) name = n;
  const im = ICON[name]; const p = iconPos(it, t, P); if (!im || !p) return;
  const h = (it.size || 90) * UI, s = back(k) * (1 - easeOut(out)), bob = it.bob ? Math.sin(t * 2.4 + (it.seed || 0)) * 3 * UI : 0;
  ctx.save(); ctx.globalAlpha = clamp(k * 3) * (1 - out);
  if (it.glow) { const g = ctx.createRadialGradient(p[0], p[1], 0, p[0], p[1], h * 0.9); g.addColorStop(0, 'rgba(255,220,120,0.55)'); g.addColorStop(1, 'rgba(255,220,120,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p[0], p[1], h * 0.9, 0, 7); ctx.fill(); }
  if (it.frame) { portraitFrame(im, p[0], p[1] + bob, h * s, it.frame, it.color || '#7a1f2b'); }
  else { ctx.translate(p[0], p[1] + bob); ctx.scale(s, s); drawIconImg(im, 0, 0, h, { flip: it.flip || (it.autoFlip && (it._dir || 0) < 0) }); }
  ctx.restore();
  if (it.label) label(p[0] + (it.lx || 0) * UI, p[1] + (it.frame ? h * 0.72 : h * 0.62) + (it.ly || 0) * UI, it.label, prog(t, it.t0 + 0.15, it.t0 + 0.5) * (1 - out), { size: it.lsize || 20, dark: it.ldark });
  if (it._dead !== undefined && t >= it._dead) deadX(p[0], p[1] + bob, h * 0.55, prog(t, it._dead, it._dead + 0.35));
  if (it._fire !== undefined && t >= it._fire) fireFx(p[0], p[1] - h * 0.1, h * (it.fireSize || 0.9), t, clamp((t - it._fire) * 2) * (1 - out));
  if (it._ring !== undefined && t >= it._ring) goldRing(p, h * 0.75, t, clamp((t - it._ring) * 3) * (1 - out));
}
function portraitFrame(im, x, y, h, kind, color) {
  ctx.save(); ctx.translate(x, y);
  const r = h / 2; const path = () => { ctx.beginPath(); if (kind === 'circle') ctx.arc(0, 0, r, 0, 7); else { ctx.moveTo(0, -r); ctx.lineTo(r, 0); ctx.lineTo(0, r); ctx.lineTo(-r, 0); ctx.closePath(); } };
  ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 12 * UI; ctx.shadowOffsetY = 4 * UI; ctx.fillStyle = color; path(); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.save(); path(); ctx.clip(); const ih = h * (kind === 'circle' ? 1.05 : 0.92), iw = ih * im.width / im.height; ctx.drawImage(im, -iw / 2, -ih * (kind === 'circle' ? 0.47 : 0.5), iw, ih); ctx.restore();
  ctx.lineWidth = 4 * UI; ctx.strokeStyle = '#fff'; path(); ctx.stroke(); ctx.restore();
}
function deadX(x, y, r, k) {
  if (k <= 0) return; ctx.save(); ctx.translate(x, y); ctx.scale(back(k), back(k)); ctx.globalAlpha = clamp(k * 2);
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
  ctx.strokeStyle = '#e01b24'; ctx.lineWidth = r * 0.28; ctx.lineCap = 'round'; ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 6 * UI;
  ctx.beginPath(); ctx.moveTo(-r * 0.62, -r * 0.62); ctx.lineTo(r * 0.62, r * 0.62); ctx.moveTo(r * 0.62, -r * 0.62); ctx.lineTo(-r * 0.62, r * 0.62); ctx.stroke(); ctx.restore();
}
function goldRing(p, r, t, k) {
  if (k <= 0 || !p) return; ctx.save(); ctx.globalAlpha = k; ctx.strokeStyle = '#ffc933'; ctx.lineWidth = 4 * UI; ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 8 * UI;
  ctx.beginPath(); ctx.arc(p[0], p[1], r, 0, 7); ctx.stroke(); const ph = (t * 0.8) % 1; ctx.globalAlpha = k * (1 - ph) * 0.7; ctx.lineWidth = 2.5 * UI; ctx.beginPath(); ctx.arc(p[0], p[1], r * (1 + ph * 0.7), 0, 7); ctx.stroke(); ctx.restore();
}

// ---- fire + smoke (cartoon flames like the reference) ----
function flame(x, y, h, ph, a) {
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); const s = 0.85 + 0.25 * Math.sin(ph * 9.0), w = h * 0.42;
  const g = ctx.createLinearGradient(0, 0, 0, -h * s); g.addColorStop(0, '#ff5a00'); g.addColorStop(0.55, '#ffa600'); g.addColorStop(1, '#ffe14d');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-w, 0); ctx.quadraticCurveTo(-w * 1.05, -h * 0.45 * s, Math.sin(ph * 5) * w * 0.3, -h * s); ctx.quadraticCurveTo(w * 1.05, -h * 0.45 * s, w, 0); ctx.quadraticCurveTo(0, h * 0.18, -w, 0); ctx.fill();
  ctx.fillStyle = 'rgba(255,245,180,0.9)'; ctx.beginPath(); ctx.ellipse(0, -h * 0.18 * s, w * 0.35, h * 0.22 * s, 0, 0, 7); ctx.fill(); ctx.restore();
}
function smokePuff(x, y, r, a, c = '40,38,40') {
  const g = ctx.createRadialGradient(x, y, r * 0.1, x, y, r); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(0.65, `rgba(${c},${a * 0.6})`); g.addColorStop(1, `rgba(${c},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
}
function fireFx(x, y, size, t, k) {
  if (k <= 0) return; ctx.save();
  for (let i = 0; i < 7; i++) { const u = ((t * 0.35) + hash(i, 3)) % 1; smokePuff(x + (hash(i) - 0.5) * size * 0.6 + u * size * 0.35, y - size * 0.3 - u * size * 1.4, size * (0.28 + u * 0.45), 0.75 * k * Math.sin(u * Math.PI)); }
  const n = 5; for (let i = 0; i < n; i++) { const fx = x + (i - (n - 1) / 2) * size * 0.26, hh = size * (0.42 + 0.3 * hash(i, 7)) * (0.9 + 0.15 * Math.sin(t * 11 + i * 2)); flame(fx, y + size * 0.12 + Math.abs(i - 2) * size * 0.04, hh * k, t + i * 0.7, Math.min(1, k * 1.5)); }
  ctx.restore();
}
// ---- battle dust / musket smoke ----
function dustFx(p, r, t, k, seed = 1, tone = '214,200,170') {
  if (k <= 0 || !p) return; ctx.save();
  for (let i = 0; i < 12; i++) { const u = ((t * 0.22) + hash(i, seed)) % 1, a = hash(i, seed + 2) * 7, d = r * (0.2 + 0.7 * hash(i, seed + 4));
    smokePuff(p[0] + Math.cos(a) * d + u * r * 0.25, p[1] + Math.sin(a) * d * 0.55 - u * r * 0.2, r * (0.35 + 0.35 * u), 0.8 * k * Math.sin(u * Math.PI), tone); }
  for (let i = 0; i < 3; i++) { const ph = (t * 1.7 + hash(i, seed + 9)) % 1; if (ph < 0.12) { const a = hash(i + Math.floor(t * 1.7), seed) * 7, d = r * 0.5 * hash(i, seed + 5);
    ctx.globalAlpha = k * (1 - ph / 0.12); ctx.fillStyle = '#fff3b0'; ctx.beginPath(); ctx.arc(p[0] + Math.cos(a) * d, p[1] + Math.sin(a) * d * 0.5, r * 0.09, 0, 7); ctx.fill(); ctx.globalAlpha = 1; } }
  ctx.restore();
}
function boomFx(p, r, t, t0) {
  const u = (t - t0) / 1.4; if (u < 0 || u > 1 || !p) return; ctx.save();
  if (u < 0.15) { ctx.globalAlpha = 1 - u / 0.15; const g = ctx.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * 1.3); g.addColorStop(0, '#fff6c8'); g.addColorStop(0.4, '#ffb02e'); g.addColorStop(1, 'rgba(255,90,0,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p[0], p[1], r * 1.3, 0, 7); ctx.fill(); }
  ctx.globalAlpha = (1 - u) * 0.8; ctx.strokeStyle = '#fff'; ctx.lineWidth = 3 * UI; ctx.beginPath(); ctx.arc(p[0], p[1], r * (0.3 + u * 1.4), 0, 7); ctx.stroke(); ctx.globalAlpha = 1;
  for (let i = 0; i < 6; i++) smokePuff(p[0] + Math.cos(i) * r * 0.5 * u, p[1] + Math.sin(i * 1.3) * r * 0.3 * u - u * r * 0.4, r * (0.35 + u * 0.4), 0.7 * (1 - u));
  ctx.restore();
}

// ---- troop formations ----
function unitsItem(it, t, P) {
  const im = ICON[it.icon]; if (!im) return;
  const kin = prog(t, it.t0, it.t0 + 0.6), kout = prog(t, it.t1 - 0.4, it.t1); if (kin <= 0 || kout >= 1) return;
  // position along keyframed moves [[t, ll, dur]]
  let ll = it.ll, moving = false; for (const m of it._moves) { if (t >= m.t) { const u = ease(prog(t, m.t, m.t + m.dur)); ll = [lerp(m.from[0], m.ll[0], u), lerp(m.from[1], m.ll[1], u)]; moving = u > 0 && u < 1; } }
  const c = P(ll); if (!c) return;
  const rows = it.rows || 2, cols = it.cols || 5, gx = (it.gap || 40) * UI, gy = (it.gapY || it.gap * 0.75 || 30) * UI, h = (it.size || 44) * UI, n = rows * cols;
  const lost = it._loss.reduce((a, l) => t >= l.t ? Math.max(a, l.frac * prog(t, l.t, l.t + 1.2)) : a, 0);
  const rout = it._rout !== undefined ? prog(t, it._rout, it._rout + 2.2) : 0;
  const ang = it.angle || 0, ca = Math.cos(ang), sa = Math.sin(ang);
  const list = [];
  for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++) {
    const i = r * cols + q; const front = it.frontRow === 'last' ? rows - 1 - r : r; // row 0 = front line by default
    const order = front * cols + (hash(i, 4) * cols | 0) * 0.01; // front rows die first
    const dies = order < lost * n ? prog(lost * n - order, 0, 1) : 0;
    let dx = (q - (cols - 1) / 2) * gx + (hash(i, 2) - 0.5) * gx * 0.18, dy = (r - (rows - 1) / 2) * gy + (hash(i, 3) - 0.5) * gy * 0.15;
    let x = c[0] + dx * ca - dy * sa, y = c[1] + dx * sa + dy * ca;
    if (rout > 0) { const d = it.routDir || [0, 1]; x += (d[0] * 260 + (hash(i, 6) - 0.5) * 160) * UI * ease(rout); y += (d[1] * 260 + (hash(i, 7) - 0.5) * 110) * UI * ease(rout); }
    const a = clamp(kin * 1.6 - hash(i, 5) * 0.5) * (1 - kout) * (1 - dies) * (1 - clamp(rout * 1.4 - hash(i, 8) * 0.4));
    if (a > 0.01) list.push([x, y, a, i]);
  }
  list.sort((u, v) => u[1] - v[1]);
  for (const [x, y, a, i] of list) {
    const bob = moving || rout > 0 ? -Math.abs(Math.sin(t * 9 + i)) * 4 * UI : 0;
    ctx.save(); ctx.globalAlpha = a;
    ctx.fillStyle = it.color || '#c0392b'; ctx.strokeStyle = 'rgba(255,255,255,0.95)'; ctx.lineWidth = 2 * UI;
    ctx.beginPath(); ctx.ellipse(x, y + h * 0.46, h * 0.36, h * 0.13, 0, 0, 7); ctx.fill(); ctx.stroke();
    drawIconImg(im, x, y + bob, h, { flip: it.flip, shadow: false }); ctx.restore();
  }
  if (it.emblem) { const ep = [c[0] + (it.emblemOff ? it.emblemOff[0] : (cols / 2 + 0.9) * gx), c[1] + (it.emblemOff ? it.emblemOff[1] : 0)]; ctx.save(); ctx.globalAlpha = clamp(kin * 2) * (1 - kout) * (1 - rout); diamondBadge(ep[0], ep[1], 26 * UI, it.color || '#c0392b', it.emblem); ctx.restore(); }
}
function diamondBadge(x, y, r, color, txt) {
  ctx.save(); ctx.translate(x, y); ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 8 * UI; ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(0, -r); ctx.lineTo(r, 0); ctx.lineTo(0, r); ctx.lineTo(-r, 0); ctx.closePath(); ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.lineWidth = 3 * UI; ctx.strokeStyle = '#fff'; ctx.stroke();
  if (ICON[txt]) { const im = ICON[txt]; const hh = r * 1.15, ww = hh * im.width / im.height; ctx.drawImage(im, -ww / 2, -hh / 2, ww, hh); }
  else if (txt) { ctx.fillStyle = '#fff'; ctx.font = `${r * 0.8}px MX`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, r * 0.05); }
  ctx.restore();
}

// ---- drawn line (river, road, route, front) ----
function lineItem(it, t, P) {
  const k = life(t, it.t0, it.t1, 0.01, 0.4); if (k <= 0) return; const pts = it.pts.map(P); if (pts.some(p => !p)) return;
  const u = ease(prog(t, it.t0, it.t0 + (it.dur || 1.5))); const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const tot = L[L.length - 1] * u; ctx.save(); ctx.globalAlpha = k; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.strokeStyle = it.color || '#5ec8ff'; ctx.lineWidth = (it.width || 6) * UI; if (it.dash) ctx.setLineDash(it.dash.map(d => d * UI));
  ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 6 * UI; ctx.beginPath(); ctx.moveTo(...pts[0]);
  let end = pts[0]; for (let i = 1; i < pts.length; i++) { if (L[i] <= tot) { ctx.lineTo(...pts[i]); end = pts[i]; } else { const f = (tot - L[i - 1]) / (L[i] - L[i - 1]); end = [lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)]; ctx.lineTo(...end); break; } }
  ctx.stroke(); ctx.restore();
  if (it.label) { const lp = P(it.lll || it.pts[Math.floor(it.pts.length / 2)]); if (lp) label(lp[0] + (it.lx || 0) * UI, lp[1] + (it.ly || 0) * UI, it.label, prog(t, it.t0 + 0.4, it.t0 + 0.8) * k, { size: 19 }); }
}
// ---- time-zone lines ----
function tzItem(it, t, P) {
  const k = life(t, it.t0, it.t1, 0.01, 0.4); if (k <= 0) return;
  it.lons.forEach((lon, i) => { const a = prog(t, it.t0 + i * (it.step || 0.22), it.t0 + i * (it.step || 0.22) + 0.35); if (a <= 0) return; const p = P([lon, it.lat || 60]); if (!p) return;
    ctx.save(); ctx.globalAlpha = a * k; ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 2.5 * UI; ctx.setLineDash([12 * UI, 9 * UI]); ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 5 * UI;
    const y1 = lerp(130 * UI, H - 190 * UI, easeOut(a)); ctx.beginPath(); ctx.moveTo(p[0], 130 * UI); ctx.lineTo(p[0], y1); ctx.stroke(); ctx.restore();
    if (i < it.lons.length - 1) { const q = P([it.lons[i + 1], it.lat || 60]); if (q) label((p[0] + q[0]) / 2, 150 * UI, String(i + 1), a * k, { size: 24, color: '#e01b24' }); } });
}
// ---- versus card (two portraits, crossed swords, army sizes) ----
function versusItem(it, t) {
  const k = life(t, it.t0, it.t1, 0.4, 0.35); if (k <= 0) return; const cw = 300 * UI, ch = 380 * UI, gap = 150 * UI, cy = (it.y || 470) * UI;
  [it.a, it.b].forEach((s, j) => {
    const kk = prog(t, it.t0 + j * 0.25, it.t0 + j * 0.25 + 0.45) * (1 - prog(t, it.t1 - 0.35, it.t1)); if (kk <= 0) return;
    const cx = W / 2 + (j ? 1 : -1) * (cw / 2 + gap / 2); ctx.save(); ctx.globalAlpha = clamp(kk * 2); ctx.translate(cx, cy); const sc = back(Math.min(1, kk * 1.1)); ctx.scale(sc, sc);
    ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 30 * UI; ctx.fillStyle = s.color || '#6b1e2a'; ctx.beginPath(); ctx.roundRect(-cw / 2, -ch / 2, cw, ch, 14 * UI); ctx.fill(); ctx.shadowColor = 'transparent';
    const g = ctx.createLinearGradient(0, -ch / 2, 0, ch / 2); g.addColorStop(0, 'rgba(255,255,255,0.18)'); g.addColorStop(1, 'rgba(0,0,0,0.45)'); ctx.fillStyle = g; ctx.fill();
    const im = ICON[s.img]; if (im) { ctx.save(); ctx.beginPath(); ctx.roundRect(-cw / 2 + 10 * UI, -ch / 2 + 10 * UI, cw - 20 * UI, ch * 0.7, 10 * UI); ctx.clip(); const ih = ch * 0.74, iw = ih * im.width / im.height; ctx.drawImage(im, -iw / 2, -ch / 2 + 14 * UI, iw, ih); ctx.restore(); }
    ctx.strokeStyle = 'rgba(255,215,120,0.9)'; ctx.lineWidth = 3 * UI; ctx.beginPath(); ctx.roundRect(-cw / 2, -ch / 2, cw, ch, 14 * UI); ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.font = `${26 * UI}px MX`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s.name, 0, ch * 0.26);
    if (s.num !== undefined) { const v = lerp(0, s.num, easeOut(prog(t, it.t0 + 0.5 + j * 0.25, it.t0 + 1.7 + j * 0.25))); ctx.fillStyle = '#ffd23f'; ctx.font = `${36 * UI}px MX`; ctx.fillText((s.approx === false ? '' : '≈ ') + (Math.round(v / (s.round || 1000)) * (s.round || 1000)).toLocaleString('en-US').replace(/,/g, ' '), 0, ch * 0.4); }
    else if (s.sub) { ctx.fillStyle = '#ffd23f'; ctx.font = `${30 * UI}px MX`; ctx.fillText(s.sub, 0, ch * 0.4); }
    ctx.restore(); });
  const sk = prog(t, it.t0 + 0.55, it.t0 + 0.95) * (1 - prog(t, it.t1 - 0.35, it.t1)); if (sk > 0 && ICON.swords) { ctx.save(); ctx.globalAlpha = clamp(sk * 2); ctx.translate(W / 2, cy); ctx.rotate((1 - easeOut(sk)) * 1.2); drawIconImg(ICON.swords, 0, 0, 110 * UI * back(sk)); ctx.restore(); }
}
// ---- portrait card sliding in from the side (name + years) ----
function cardItem(it, t) {
  const k = life(t, it.t0, it.t1, 0.4, 0.35); if (k <= 0) return; const im = ICON[it.img] || IMG[it.photo]; if (!im) return;
  const cw = (it.w || 300) * UI, ch = (it.h || 380) * UI, side = it.side || 'right', m = 60 * UI;
  const cx = side === 'right' ? W - m - cw / 2 + (1 - easeOut(k)) * 200 * UI : m + cw / 2 - (1 - easeOut(k)) * 200 * UI, cy = (it.y || 400) * UI;
  ctx.save(); ctx.globalAlpha = clamp(k * 1.8); ctx.translate(cx, cy);
  ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 30 * UI; ctx.fillStyle = it.color || 'rgba(30,24,20,0.95)'; ctx.beginPath(); ctx.roundRect(-cw / 2, -ch / 2, cw, ch, 12 * UI); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.save(); ctx.beginPath(); ctx.roundRect(-cw / 2 + 9 * UI, -ch / 2 + 9 * UI, cw - 18 * UI, ch - 18 * UI, 8 * UI); ctx.clip();
  const sc = Math.max((cw - 18 * UI) / im.width, (ch - 18 * UI) / im.height) * (1.02 + 0.04 * prog(t, it.t0, it.t1)); const iw = im.width * sc, ih = im.height * sc;
  ctx.drawImage(im, -iw / 2, -ch / 2 + 9 * UI - (it.photo ? (ih - ch) * 0.2 : 0), iw, ih);
  const g = ctx.createLinearGradient(0, ch * 0.05, 0, ch / 2); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(-cw / 2, -ch / 2, cw, ch); ctx.restore();
  ctx.strokeStyle = 'rgba(255,215,120,0.85)'; ctx.lineWidth = 3 * UI; ctx.beginPath(); ctx.roundRect(-cw / 2, -ch / 2, cw, ch, 12 * UI); ctx.stroke();
  ctx.fillStyle = '#fff'; ctx.font = `italic ${30 * UI}px MX`; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillText(it.name, -cw / 2 + 22 * UI, ch / 2 - 48 * UI);
  if (it.sub) { ctx.fillStyle = '#ffd23f'; ctx.font = `${20 * UI}px M8`; ctx.fillText(it.sub, -cw / 2 + 22 * UI, ch / 2 - 20 * UI); }
  ctx.restore();
}
// ---- row of squares filling (years, losses ...) ----
function squaresItem(it, t) {
  const k = life(t, it.t0, it.t1, 0.3, 0.3); if (k <= 0) return; const n = it.n, s = (it.size || 26) * UI, g = s * 0.35, w = n * s + (n - 1) * g;
  const x0 = (it.x ? it.x * UI : W / 2) - w / 2, y = (it.y || 210) * UI, f = n * prog(t, it.t0 + 0.2, it.t0 + 0.2 + (it.dur || 2));
  ctx.save(); ctx.globalAlpha = clamp(k * 2);
  for (let i = 0; i < n; i++) { ctx.fillStyle = i < f ? (it.color || '#e01b24') : 'rgba(20,20,24,0.8)'; ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 1.5 * UI; ctx.beginPath(); ctx.roundRect(x0 + i * (s + g), y - s / 2, s, s, 3 * UI); ctx.fill(); ctx.stroke(); }
  strokeText(String(Math.min(n, Math.ceil(f))) + (it.suffix || ''), x0 + w + 30 * UI, y, 40 * UI, { align: 'left', font: 'MX', sw: 0.15 });
  if (it.label) strokeText(it.label, W / 2, y + s + 12 * UI, 24 * UI, { font: 'M8', sw: 0.2 });
  ctx.restore();
}
// ---- numbered round badges collecting at the bottom (reasons, causes) ----
function badgesItem(it, t) {
  const k = life(t, it.t0, it.t1, 0.3, 0.35); if (k <= 0) return; const n = it.list.length, r = (it.r || 58) * UI, gap = r * 2.5, x0 = W / 2 - (n - 1) * gap / 2, y = (it.y || 820) * UI;
  it.list.forEach((b, i) => { const a = prog(t, b._t, b._t + 0.4) * clamp(k * 2); if (a <= 0) return; const x = x0 + i * gap;
    ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(back(a), back(a));
    ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 14 * UI; ctx.fillStyle = '#2a1d14'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.shadowColor = 'transparent';
    const im = ICON[b.img]; if (im) { ctx.save(); ctx.beginPath(); ctx.arc(0, 0, r - 5 * UI, 0, 7); ctx.clip(); const hh = r * 1.5, ww = hh * im.width / im.height; ctx.drawImage(im, -ww / 2, -hh / 2, ww, hh); ctx.restore(); }
    ctx.lineWidth = 5 * UI; ctx.strokeStyle = b.bad ? '#e01b24' : '#e8b545'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.stroke();
    if (b.n !== undefined || b.q) { ctx.fillStyle = '#e8b545'; ctx.beginPath(); ctx.arc(-r * 0.72, -r * 0.72, r * 0.32, 0, 7); ctx.fill(); ctx.fillStyle = '#1a1a1a'; ctx.font = `${r * 0.38}px MX`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(b.q ? '?' : String(b.n), -r * 0.72, -r * 0.7); }
    ctx.restore(); if (b.text) label(x, y + r + 22 * UI, b.text, a, { size: 18, dark: true }); });
}
// ---- minimap inset (top-left) ----
function minimapItem(it, t) {
  const k = life(t, it.t0, it.t1, 0.3, 0.3); if (k <= 0 || !window.LAND) return; const w = 300 * UI, h = 190 * UI, x = 34 * UI, y = 34 * UI;
  const pr = d3.geoMercator().center(it.view.slice(0, 2)).scale(it.view[2] * UI).translate([x + w / 2, y + h / 2]); const pa = d3.geoPath(pr, ctx);
  ctx.save(); ctx.globalAlpha = clamp(k * 2); ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 16 * UI; ctx.fillStyle = '#0c1424'; ctx.beginPath(); ctx.roundRect(x, y, w, h, 8 * UI); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.save(); ctx.beginPath(); ctx.roundRect(x, y, w, h, 8 * UI); ctx.clip(); ctx.beginPath(); pa(window.LAND); ctx.fillStyle = '#5d6066'; ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1; ctx.stroke();
  if (it.fill) for (const f of it.fill) { ctx.beginPath(); for (const id of f.ids) if (countries[id]) pa(countries[id]); ctx.fillStyle = f.color; ctx.fill(); }
  if (window.HIDE_IDS) { ctx.fillStyle = '#0c1424'; for (const id of window.HIDE_IDS) { const f = countries[id]; if (f) { ctx.beginPath(); pa(f); ctx.fill(); } } }
  const p = pr(it.ll); ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 3 * UI; ctx.strokeRect(p[0] - 14 * UI, p[1] - 10 * UI, 28 * UI, 20 * UI); ctx.restore();
  ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.lineWidth = 2 * UI; ctx.beginPath(); ctx.roundRect(x, y, w, h, 8 * UI); ctx.stroke(); ctx.restore();
}
// ---- size comparison circles ----
function sizecmpItem(it, t) {
  const k = life(t, it.t0, it.t1, 0.3, 0.3); if (k <= 0) return; const y = (it.y || 760) * UI, x = (it.x || 300) * UI;
  const ra = (it.ra || 16) * UI, rb = (it.rb || 16) * UI * lerp(1, it.ratio || 4.5, easeOut(prog(t, it.t0 + 0.4, it.t0 + 1.4)));
  ctx.save(); ctx.globalAlpha = clamp(k * 2); ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 10 * UI;
  ctx.fillStyle = it.ca || '#2b6cff'; ctx.beginPath(); ctx.arc(x, y, ra, 0, 7); ctx.fill(); ctx.fillStyle = it.cb || '#e01b24'; ctx.beginPath(); ctx.arc(x + ra + 30 * UI + rb, y, rb, 0, 7); ctx.fill(); ctx.restore();
  if (it.text) label(x + ra + 30 * UI + rb, y - rb - 26 * UI, it.text, k, { size: 24, color: '#d4a017' });
}
