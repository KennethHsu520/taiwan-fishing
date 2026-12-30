const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const out = process.argv[2], J = JSON.parse(fs.readFileSync(path.join(out, 'svg.json')));
  const b = await chromium.launch(), p = await b.newPage();
  for (const j of J) {
    await p.setViewportSize({ width: j.w, height: j.h });
    await p.setContent('<body style="margin:0">' + j.svg + '</body>');
    await p.screenshot({ path: path.join(out, j.id + '.png') });
  }
  await b.close();
})();
