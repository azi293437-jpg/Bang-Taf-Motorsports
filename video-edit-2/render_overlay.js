// Render overlay.html frame-by-frame to transparent PNGs.
// usage: node render_overlay.js <outDir> <fps> <duration>   |  node render_overlay.js <outDir> times 1.5,7.9,...
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [outDir, mode, arg] = process.argv.slice(2);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(__dirname, 'overlay.html'));
  await page.evaluate(() => document.fonts.ready);
  let times;
  if (mode === 'times') times = arg.split(',').map(Number);
  else { const fps = +mode, dur = +arg; times = Array.from({ length: Math.round(fps * dur) }, (_, i) => i / fps); }
  const t0 = Date.now();
  for (let i = 0; i < times.length; i++) {
    await page.evaluate(t => window.render(t), times[i]);
    const name = mode === 'times' ? `t_${times[i].toFixed(2)}.png` : `${String(i).padStart(5, '0')}.png`;
    await page.screenshot({ path: path.join(outDir, name), omitBackground: true });
    if (i % 200 === 0) console.log(i, '/', times.length, ((Date.now() - t0) / 1000).toFixed(1) + 's');
  }
  await browser.close();
})();
