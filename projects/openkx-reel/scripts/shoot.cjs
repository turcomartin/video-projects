// Screenshots of the live site https://openkx.ai.
// Run: node scripts/shoot.cjs (English)  or  LANG_SITE=es node scripts/shoot.cjs (Spanish)
const ES = process.env.LANG_SITE === 'es';
const URL = ES ? 'https://openkx.ai/' : 'https://openkx.ai/en/';
const OUT = ES ? 'public/shots/es/' : 'public/shots/';
const { chromium } = require('playwright');

async function open(b, opts) {
  const p = await b.newPage({ ...opts, locale: ES ? 'es-ES' : 'en-US' });
  await p.goto(URL, { waitUntil: 'networkidle' });
  // Close the cookie banner the way a visitor does
  const rej = p.getByRole('button', { name: /Reject non-essential|Rechazar/i });
  if (await rej.count()) await rej.first().click().catch(() => {});
  await p.waitForTimeout(1200);
  return p;
}

(async () => {
  const b = await chromium.launch();
  // desktop
  let p = await open(b, { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  await p.screenshot({ path: OUT + 'desktop-hero.png' });
  const steps = p.locator('.dm-step');
  for (let i = 0; i < 4; i++) {
    await steps.nth(i).click(); await p.waitForTimeout(4500); // let the in-app animation finish
    await p.locator('#demo-app .dm-screen').screenshot({ path: OUT + `app-${i + 1}.png` });
  }
  for (const [cls, name] of [['.kxp', 'play'], ['.eco-section', 'eco']]) {
    await p.locator(cls).scrollIntoViewIfNeeded(); await p.waitForTimeout(1200);
    await p.locator(cls).screenshot({ path: OUT + `desktop-${name}.png` });
  }
  // mobile
  p = await open(b, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3 });
  await p.screenshot({ path: OUT + 'mobile-hero.png' });
  await p.screenshot({ path: OUT + 'mobile-full.png', fullPage: true });
  await b.close();
})();
