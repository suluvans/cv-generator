// Kullanım: node still.js <sayfa?parametreler> <çıktı.png> [genişlik] [yükseklik]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [page_, out, w = 800, h = 1000] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: +w, height: +h } });
  page.on('pageerror', e => console.log('pageerror:', e.message));
  await page.goto('file://' + path.join(__dirname, page_));
  await page.waitForFunction(() => window.ready === true);
  await page.screenshot({ path: out });
  await browser.close();
})();
