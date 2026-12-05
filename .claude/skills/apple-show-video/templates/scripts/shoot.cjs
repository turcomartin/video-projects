// Template from the apple-show-video skill. Edit URL, OUT, and the section ids.
const URL = process.env.SITE_URL || 'http://localhost:4321/';
const OUT = process.env.OUT || 'public/shots/';
// CSS selectors of floating UI to hide in screenshots (chat bubbles, cookie bars, toggles).
const HIDE = process.env.HIDE || '.meteor-button';
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const out = OUT;
  // desktop
  let p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  await p.goto(URL, { waitUntil: 'networkidle' }); await p.addStyleTag({content: HIDE + '{display:none!important}'}); await p.waitForTimeout(1500);
  await p.screenshot({ path: out + 'desktop-hero.png' });
  for (const id of ['work', 'experience', 'about']) {
    await p.evaluate(i => document.getElementById(i)?.scrollIntoView(), id); await p.waitForTimeout(800);
    await p.screenshot({ path: out + `desktop-${id}.png` });
  }
  // mobile
  p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3 });
  await p.goto(URL, { waitUntil: 'networkidle' }); await p.addStyleTag({content: HIDE + '{display:none!important}'}); await p.waitForTimeout(1500);
  await p.screenshot({ path: out + 'mobile-hero.png' });
  await p.screenshot({ path: out + 'mobile-full.png', fullPage: true });
  await b.close();
})();
