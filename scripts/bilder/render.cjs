// Aufruf: NODE_PATH=$(npm root -g) node scripts/bilder/render.cjs <ansichten.json> <three-ordner> <stl-ordner>
// Lädt render.html in Chromium (Playwright), liefert Dateien direkt von der Platte aus (kein Server nötig)
// und schreibt je Ansicht ein PNG (Feld "out").
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [cfgFile, threeDir, stlDir] = process.argv.slice(2);
  const cfgs = JSON.parse(fs.readFileSync(cfgFile));
  const b = await chromium.launch();
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.route('http://bilder.local/**', route => {
    const u = new URL(route.request().url()).pathname;
    let f;
    if (u === '/render.html') f = path.join(__dirname, 'render.html');
    else if (u.startsWith('/three/')) f = path.join(threeDir, u.slice(7));
    else if (u.startsWith('/stl/')) f = path.join(stlDir, decodeURIComponent(u.slice(5)));
    if (!f || !fs.existsSync(f)) return route.fulfill({status: 404, body: ''});
    const type = f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream';
    route.fulfill({status: 200, contentType: type, body: fs.readFileSync(f)});
  });
  await p.goto('http://bilder.local/render.html');
  await p.waitForFunction('window.ready');
  for (const c of cfgs) {
    const u = await p.evaluate(c => window.renderView(c), c);
    fs.writeFileSync(c.out, Buffer.from(u.split(',')[1], 'base64'));
    console.log('geschrieben', c.out);
  }
  if (errs.length) console.log(errs.join('\n'));
  await b.close();
})();
