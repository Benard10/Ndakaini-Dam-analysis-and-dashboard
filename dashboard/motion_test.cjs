const { chromium } = require('@playwright/test'),
  { pathToFileURL } = require('url'),
  assert = require('node:assert/strict');
(async () => {
  const b = await chromium.launch({
    channel: 'msedge',
    headless: true,
    args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'],
  });
  try {
    const p = await b.newPage({ viewport: { width: 1366, height: 768 } });
    p.setDefaultTimeout(20000);
    p.on('pageerror', (e) => {
      console.error(e.message);
      process.exitCode = 1;
    });
    await p.goto(pathToFileURL(require('path').resolve('Ndakaini_Dashboard.html')).href, {
      timeout: 60000,
    });
    await p.click('#analysisMode');
    await p.waitForTimeout(2000);
    const frame = () => p.locator('#currentArrows').evaluate((c) => c.toDataURL());
    async function moving(expect) {
      const a = await frame();
      await p.waitForTimeout(400);
      assert.equal(a !== (await frame()), expect);
    }
    await moving(true);
    await p.screenshot({ path: 'animated-streams.jpg' });
    await p.click('#layersTab');
    await p.click('#motion');
    await moving(false);
    await p.click('#motion');
    await p.uncheck('#streams');
    assert.equal(
      await p.locator('#currentArrows').evaluate((c) =>
        c
          .getContext('2d')
          .getImageData(0, 0, c.width, c.height)
          .data.some((v) => v),
      ),
      false,
    );
    await p.check('#streams');
    await p.click('#expand');
    await p.waitForTimeout(800);
    await moving(true);
    await p.click('#layersTab');
    await p.click('#basinToggle');
    await p.waitForTimeout(800);
    await moving(true);
    await p.emulateMedia({ reducedMotion: 'reduce' });
    await p.reload({ timeout: 60000 });
    await p.click('#analysisMode');
    await p.waitForTimeout(1600);
    await moving(false);
    assert.equal(await p.getAttribute('#motion', 'aria-pressed'), 'false');
    console.log(
      'Stream movement, pause, visibility, catchment, expanded view passed',
      await p.innerText('#warn'),
    );
  } finally {
    await b.close();
  }
})();
