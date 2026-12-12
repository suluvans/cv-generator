// Kare kare render. Kullanım: node render.js <sayfa> <çıktı_klasörü> <süre_sn> [başlangıç_karesi] [bitiş_karesi] [fps]
//   tek kareler için: node render.js <sayfa> <klasör> t=1.5,3.2
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
(async () => {
  const [pg, out, durOrTimes, s0, s1, fpsArg] = process.argv.slice(2);
  const fps = +(fpsArg || 30);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', e => console.log('pageerror:', e.message));
  page.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  await page.goto('file://' + path.join(__dirname, pg));
  await page.waitForFunction(() => window.ready === true, null, { timeout: 120000 });
  let jobs;
  if (durOrTimes.startsWith('t=')) jobs = durOrTimes.slice(2).split(',').map(v => [+v, `t_${v}.png`]);
  else { const n = Math.round(+durOrTimes * fps), a = +(s0 || 0), b = Math.min(n, +(s1 || n)); jobs = []; for (let i = a; i < b; i++) jobs.push([i / fps, `f_${String(i).padStart(4, '0')}.png`]); }
  const t0 = Date.now();
  for (let k = 0; k < jobs.length; k++) {
    await page.evaluate(t => window.render(t), jobs[k][0]);
    await page.screenshot({ path: path.join(out, jobs[k][1]) });
    if (k % 30 === 0) console.log(`${jobs[k][1]} ${((Date.now() - t0) / (k + 1) / 1000).toFixed(2)}s/kare`);
  }
  await browser.close();
})();
