// node render/bench.js SS clipIndex t [ao0] [outPng]  -> per-frame render timing
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const { CLIPS, XF } = require('./proposal_timeline'); const ROOT = path.join(__dirname, '..');
const [SS, ci, t, ao0, out] = [+process.argv[2], +process.argv[3], +process.argv[4], process.argv[5] === '1', process.argv[6]];
const starts = []; { let s = 0; for (const c of CLIPS) { starts.push(s); s += c.dur - XF; } }
const PORT = 8600 + Math.floor(Math.random() * 100);
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': f.endsWith('.html') ? 'text/html' : f.endsWith('.js') ? 'application/javascript' : f.endsWith('.TTF') ? 'font/ttf' : 'application/octet-stream' }); r.end(d); } }); }).listen(PORT);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: SS }); p.on('pageerror', e => console.error('pageerror', e.message));
  await p.goto(`http://localhost:${PORT}/render/proposal.html?ss=${SS}${process.env.QS || ''}`); await p.waitForFunction('window.R && window.R.ready', null, { timeout: 240000 });
  const st = tt => { const s = CLIPS[ci].fn(tt); if (ao0) s.ao = false; return s; };
  for (let k = 0; k < 3; k++) { const t0 = Date.now(); await p.evaluate(([a, s]) => window.R.frame(a, s), [starts[ci] + t + k / 30, st(t + k / 30)]); const t1 = Date.now();
    const buf = await p.screenshot({ type: 'jpeg', quality: 95, timeout: 0 }); console.log('frame', k, 'render', t1 - t0, 'shot', Date.now() - t1); if (out && k === 2) fs.writeFileSync(out, buf); }
  await b.close(); srv.close();
})();
