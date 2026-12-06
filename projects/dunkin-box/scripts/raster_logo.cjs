// Rasterize public/logo-source.svg to PNG (transparent) with Chromium. Usage: node scripts/raster_logo.cjs <width> <out.png> [bg]
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const w = +process.argv[2], out = process.argv[3], bg = process.argv[4] || 'transparent';
  const svg = fs.readFileSync('public/logo-source.svg', 'utf8');
  const h = Math.round(w * 68.356 / 352.85);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.setContent(`<html><body style="margin:0;background:${bg}">${svg.replace('<svg ', `<svg width="${w}" height="${h}" `)}</body></html>`);
  await p.screenshot({ path: out, omitBackground: bg === 'transparent' }); await b.close();
})();
