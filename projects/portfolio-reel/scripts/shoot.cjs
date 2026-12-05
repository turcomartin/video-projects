const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const out = '/home/user/mywww/video/public/shots/';
  // desktop
  let p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:4321/', { waitUntil: 'networkidle' }); await p.addStyleTag({content:'.meteor-button{display:none!important}'}); await p.waitForTimeout(1500);
  await p.screenshot({ path: out + 'desktop-hero.png' });
  for (const id of ['work', 'experience', 'about']) {
    await p.evaluate(i => document.getElementById(i)?.scrollIntoView(), id); await p.waitForTimeout(800);
    await p.screenshot({ path: out + `desktop-${id}.png` });
  }
  // mobile
  p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3 });
  await p.goto('http://localhost:4321/', { waitUntil: 'networkidle' }); await p.addStyleTag({content:'.meteor-button{display:none!important}'}); await p.waitForTimeout(1500);
  await p.screenshot({ path: out + 'mobile-hero.png' });
  await p.screenshot({ path: out + 'mobile-full.png', fullPage: true });
  await b.close();
})();
