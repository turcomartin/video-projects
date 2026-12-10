// node render.cjs <variant A|B> <scale 0.5|1> [first] [last]  -> frames/globe_<v>/f0000.png ... (skips existing)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), http = require('http');
const [V = 'A', S = '0.5', F0 = '0', F1 = '449'] = process.argv.slice(2);
const W = Math.round(1080 * +S), H = Math.round(1920 * +S);
const out = path.join(__dirname, '..', 'frames', `globe3_${V}${S === '1' ? '' : '_' + S}`);
fs.mkdirSync(out, { recursive: true });
const types = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg', '.png': 'image/png' };
const srv = http.createServer((req, res) => {
  const p = path.join(__dirname, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); } else { res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); res.end(d); } });
}).listen(0, async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('console', (m) => m.type() === 'error' && console.log('page:', m.text()));
  await p.goto(`http://localhost:${srv.address().port}/index.html?v=${V}`);
  await p.waitForFunction('window.ready === true', null, { timeout: 60000 });
  if (+F0 === 0) fs.writeFileSync(path.join(out, 'routes.json'), JSON.stringify(await p.evaluate('window.ROUTES')));
  const t0 = Date.now(); let n = 0;
  for (let f = +F0; f <= +F1; f++) {
    const fp = path.join(out, `f${String(f).padStart(4, '0')}.png`);
    const jp = fp.replace(/\.png$/, '.json');
    if (fs.existsSync(fp) && fs.existsSync(jp)) continue;
    const info = await p.evaluate((f) => window.setFrame(f), f);
    fs.writeFileSync(jp, JSON.stringify(info));
    await p.screenshot({ path: fp + '.tmp.png' }); fs.renameSync(fp + '.tmp.png', fp); n++;
  }
  console.log(`${V}: ${n} frames, ${((Date.now() - t0) / 1000 / Math.max(n, 1)).toFixed(2)} s/frame`);
  await b.close(); srv.close();
});
