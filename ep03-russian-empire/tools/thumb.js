// Thumbnail: reuses the engine page (tiles, fonts, drawing helpers) and draws a custom composition.
// usage: node tools/thumb.js out.jpg
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const GIBS = 'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/2004-08-01/GoogleMapsCompatible_Level8/';
function tile(rel) { const f = path.join(ROOT, 'tiles', rel); if (!fs.existsSync(f)) { fs.mkdirSync(path.dirname(f), { recursive: true }); try { execFileSync('curl', ['-sSf', '--retry', '3', '-o', f, GIBS + rel]); } catch { return null; } } return fs.readFileSync(f); }
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => console.log('ERR', e.message));
  await page.route('https://tiles.local/**', r => { const b = tile(new URL(r.request().url()).pathname.slice(1)); b ? r.fulfill({ status: 200, body: b, headers: { 'Content-Type': 'image/jpeg', 'Access-Control-Allow-Origin': '*' } }) : r.fulfill({ status: 404, body: '' }); });
  await page.goto(`file://${path.join(ROOT, 'engine.html')}?w=1920&h=1080`);
  await page.evaluate(() => window.ready);
  await page.evaluate(async () => {
    const cam = { lon: 75, lat: 50, s: 330 };
    const proj = d3.geoMercator().center([cam.lon, cam.lat]).scale(cam.s).translate([W / 2, H / 2]);
    const path = d3.geoPath(proj, ctx);
    await drawTiles(proj, cam.s, cam);
    ctx.fillStyle = 'rgba(4,10,22,0.35)'; ctx.fillRect(0, 0, W, H);
    if (window.HIDE_IDS) { ctx.fillStyle = 'rgba(4,10,22,0.93)'; for (const id of window.HIDE_IDS) { const f = countries[id]; if (f) { ctx.beginPath(); path(f); ctx.fill(); } } }
    for (const id of ['643','804','112','440','428','233','246','498','268','051','031','398','860','795','417','762']) { const f = countries[id]; ctx.beginPath(); path(f); ctx.globalAlpha = 0.92; ctx.fillStyle = '#e0242f'; ctx.fill(); ctx.globalAlpha = 1; ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(255,255,255,0.8)'; ctx.stroke(); }
    const vg = ctx.createRadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1150); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.75)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    const im = await new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = 'images/peter.png'; });
    const st = makeSticker(im, 10); const h = 900, w = h * st.width / st.height;
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 40; ctx.drawImage(st, W - w + 60, H - h + 40, w, h); ctx.restore();
    strokeText('HOW DID', 70, 250, 150, { align: 'left', sw: 0.14 });
    strokeText('RUSSIA GET', 70, 420, 150, { align: 'left', sw: 0.14 });
    strokeText('SO BIG?', 70, 600, 190, { align: 'left', fill: '#ffd23f', sw: 0.14 });
    callout('1600 \u2192 1914', 1, { bg: '#d7263d', size: 70, x: 330, y: 820 });
  });
  const out = process.argv[2] || path.join(ROOT, 'thumbnail.jpg');
  await page.locator('canvas').screenshot({ path: out.replace(/\.jpg$/, '_full.png') });
  await browser.close();
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', out.replace(/\.jpg$/, '_full.png'), '-vf', 'scale=1280:720', '-q:v', '2', out]);
  fs.unlinkSync(out.replace(/\.jpg$/, '_full.png'));
})();
