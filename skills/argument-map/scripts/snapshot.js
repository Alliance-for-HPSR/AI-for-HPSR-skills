// Capture a static PNG of a built argument map (desktop map view).
// Usage: node snapshot.js <map.html> <out.png> [width] [height]
// Requires playwright with chromium (set PLAYWRIGHT_EXECUTABLE or rely on default resolution).
const { chromium } = require('playwright');

(async () => {
  const [html, out, w, h] = process.argv.slice(2);
  if (!html || !out) { console.error('usage: node snapshot.js <map.html> <out.png> [w] [h]'); process.exit(1); }
  const launch = { };
  if (process.env.PLAYWRIGHT_EXECUTABLE) launch.executablePath = process.env.PLAYWRIGHT_EXECUTABLE;
  const browser = await chromium.launch(launch).catch(() =>
    chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }));
  const page = await browser.newPage({ viewport: { width: +(w || 1600), height: +(h || 1000) } });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto('file://' + require('path').resolve(html));
  await page.waitForTimeout(3500); // let the force layout settle
  // Clean capture: hide interactive chrome that means nothing on paper
  await page.evaluate(() => {
    document.body.classList.remove('list-mode'); // always capture the map view
    for (const sel of ['#controls', 'footer', 'header']) {
      const el = document.querySelector(sel); if (el) el.style.visibility = 'hidden';
    }
  });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: out });
  if (errors.length) console.error('PAGE ERRORS: ' + JSON.stringify(errors));
  console.log('wrote ' + out);
  await browser.close();
})();
