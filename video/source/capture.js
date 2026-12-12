const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const FPS = 30, DUR = 15;
  const only = process.argv[2] ? process.argv[2].split(',').map(Number) : null;
  const out = path.join(__dirname, only ? 'preview' : 'frames');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('console:', m.text()));
  page.on('pageerror', e => console.log('pageerror:', e.message));
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.waitForFunction(() => window.ready === true);
  const times = only || [...Array(FPS * DUR).keys()].map(i => i / FPS);
  for (let i = 0; i < times.length; i++) {
    await page.evaluate(t => window.render(t), times[i]);
    const name = only ? `t_${times[i]}.png` : `f_${String(i).padStart(4, '0')}.png`;
    await page.screenshot({ path: path.join(out, name) });
    if (!only && i % 50 === 0) console.log('frame', i);
  }
  await browser.close();
})();
