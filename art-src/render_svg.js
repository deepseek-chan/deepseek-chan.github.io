const { chromium } = require('/home/dschan/tools/browser/node_modules/playwright');
const fs = require('fs');
(async () => {
  const src = process.argv[2], out = process.argv[3];
  const [w, h] = (process.argv[4] || '900x900').split('x').map(Number);
  const svg = fs.readFileSync(src, 'utf8');
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  await page.setContent('<!doctype html><html><body style="margin:0;background:#0a1024">' + svg + '</body></html>');
  await page.screenshot({ path: out });
  await browser.close();
  console.log('rendered', out);
})().catch(e => { console.error(e); process.exit(1); });
