// Render SVG jobs from stdin to transparent PNG files with Playwright.
const { chromium } = require('playwright');
const fs = require('fs');

/**
 * Render each job to a PNG file.
 * @param {{svg: string, path: string, w: number, h: number}[]} jobs SVG text in base64, output path and size in pixels.
 */
async function render(jobs) {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent('<style>body{margin:0}img{display:block;width:100vw;height:100vh}</style><img>');
  for (const job of jobs) {
    await page.setViewportSize({ width: job.w, height: job.h });
    await page.evaluate(async (data) => {
      const img = document.querySelector('img');
      img.src = `data:image/svg+xml;base64,${data}`;
      await img.decode();
    }, job.svg);
    await page.screenshot({ path: job.path, omitBackground: true });
  }
  await browser.close();
}

render(JSON.parse(fs.readFileSync(0, 'utf8')));
