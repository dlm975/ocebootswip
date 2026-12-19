const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1024 / 960 });
  await p.goto('file://' + __dirname + '/sock.html');
  await p.addStyleTag({ content: '.ttl{visibility:hidden}' });
  await p.waitForTimeout(500);
  for (let k = 0; k <= 256; k++) {
    await p.evaluate(q => render(q), k / 256);
    await p.screenshot({ path: __dirname + `/frames/f-${String(k).padStart(4, '0')}.png`, clip: { x: 0, y: 0, width: 960, height: 540 } });
  }
  await b.close();
})();
