// Crash-safe render farm worker: node render/farm.js OUTDIR [--ss 2] [--max 240]
// Every frame is saved as frames/NN/FFFFF.jpg (atomic rename), so a crash or container restart loses at most
// the frame in flight. Workers claim 30-frame chunks through lock files and exit after --max frames so a
// supervisor can relaunch them with fresh browser memory. encode_frames.py turns frames into clip_NN_name.mp4.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const { CLIPS, XF } = require('./proposal_timeline');
const ROOT = path.join(__dirname, '..');
const OUT = process.argv[2];
const arg = k => process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : null;
const SS = +(arg('--ss') || 2), MAX = +(arg('--max') || 240), CH = 30, FPS = 30;
const ORDER = (arg('--order') || CLIPS.map((_, i) => i).join(',')).split(',').map(Number);
const PORT = 8800 + Math.floor(Math.random() * 150);
const TYPES = { html: 'text/html', js: 'application/javascript', json: 'application/json', jpg: 'image/jpeg', png: 'image/png', TTF: 'font/ttf', f32: 'application/octet-stream' };
const starts = []; { let s = 0; for (const c of CLIPS) { starts.push(s); s += c.dur - XF; } }
const dirOf = ci => path.join(OUT, 'frames', String(ci).padStart(2, '0'));
const frameFile = (ci, f) => path.join(dirOf(ci), String(f).padStart(5, '0') + '.jpg');
const alive = pid => { try { process.kill(pid, 0); return true; } catch (e) { return false; } };
function claim() {
  for (const ci of ORDER) {
    const n = Math.round(CLIPS[ci].dur * FPS); fs.mkdirSync(dirOf(ci), { recursive: true });
    if (CLIPS[ci].reuse) continue;
    for (let c0 = 0; c0 < n; c0 += CH) {
      const c1 = Math.min(n, c0 + CH); let todo = false;
      for (let f = c0; f < c1; f++) if (!fs.existsSync(frameFile(ci, f))) { todo = true; break; }
      if (!todo) continue;
      const lock = path.join(dirOf(ci), `.claim_${c0}`);
      try { fs.writeFileSync(lock, String(process.pid), { flag: 'wx' }); return { ci, c0, c1, lock }; }
      catch (e) { const pid = +fs.readFileSync(lock, 'utf8'); if (!alive(pid)) { fs.writeFileSync(lock, String(process.pid)); return { ci, c0, c1, lock }; } }
    }
  }
  return null;
}
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': TYPES[f.split('.').pop()] || 'application/octet-stream' }); r.end(d); } }); }).listen(PORT);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: SS });
  p.on('pageerror', e => console.error('pageerror', e.message));
  await p.goto(`http://localhost:${PORT}/render/proposal.html?ss=${SS}${process.env.QS || ''}`);
  await p.waitForFunction('window.R && window.R.ready', null, { timeout: 240000 });
  let done = 0, job;
  while (done < MAX && (job = claim())) {
    const { ci, c0, c1, lock } = job, clip = CLIPS[ci], t0 = Date.now(); let k = 0, warm = false;
    for (let f = c0; f < c1; f++) {
      const ff = frameFile(ci, f); if (fs.existsSync(ff)) continue;
      if (!warm) { for (let w = Math.max(0, f - 2); w < f; w++) await p.evaluate(([tt, s]) => window.R.frame(tt, s), [starts[ci] + w / FPS, clip.fn(w / FPS)]); warm = true; }
      await p.evaluate(([tt, s]) => window.R.frame(tt, s), [starts[ci] + f / FPS, clip.fn(f / FPS)]);
      const buf = await p.screenshot({ type: 'jpeg', quality: 95, timeout: 0 });
      fs.writeFileSync(ff + '.tmp', buf); fs.renameSync(ff + '.tmp', ff); k++; done++;
    }
    try { fs.unlinkSync(lock); } catch (e) {}
    console.log(new Date().toISOString().slice(11, 19), clip.name, `${c0}-${c1}`, k ? ((Date.now() - t0) / k / 1000).toFixed(1) + ' s/frame' : 'skip');
  }
  await b.close(); srv.close(); process.exit(job ? 0 : 3); // 3 = nothing left to do
})();
