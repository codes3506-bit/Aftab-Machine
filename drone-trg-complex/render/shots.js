// node render/shots.js OUTPREFIX '[[clipIndex, t], ...]'  -> JPEG stills (4K page, WebGL at gl ratio) for review
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const { CLIPS, XF } = require('./proposal_timeline'); const ROOT = path.join(__dirname, '..');
const starts = []; { let s = 0; for (const c of CLIPS) { starts.push(s); s += c.dur - XF; } }
const PORT = 8500 + Math.floor(Math.random() * 100), DSF = +(process.env.DSF || 1);
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': f.endsWith('.html') ? 'text/html' : f.endsWith('.js') ? 'application/javascript' : f.endsWith('.png') ? 'image/png' : f.endsWith('.jpg') ? 'image/jpeg' : 'application/octet-stream' }); r.end(d); } }); }).listen(PORT);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: DSF }); p.on('pageerror', e => console.error('pageerror', e.message)); p.on('console', m => { if (m.type() === 'error') console.error('console', m.text()); });
  await p.goto(`http://localhost:${PORT}/render/proposal.html?gl=1&shm=4096`); await p.waitForFunction('window.R && window.R.ready', null, { timeout: 240000 });
  const list = JSON.parse(process.argv[3]);
  for (const [ci, t] of list) { for (const w of [t - 2 / 30, t - 1 / 30, t]) await p.evaluate(([a, s]) => window.R.frame(a, s), [starts[ci] + w, CLIPS[ci].fn(Math.max(0, w))]);
    fs.writeFileSync(`${process.argv[2]}_${ci}_${t}.jpg`, await p.screenshot({ type: 'jpeg', quality: 90, timeout: 0 })); console.log('shot', ci, t); }
  await b.close(); srv.close();
})();
