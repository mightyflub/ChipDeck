// Renders the ChipDeck app icon into every platform format.
//
//   python3 tools/icon/concepts.py <tmpdir>
//   node tools/icon/render.js <tmpdir> <concept> <repo>/app
//
// Needs Node with Playwright + Chromium (to rasterise SVG) and Python with
// Pillow (to pack the Windows .ico). See tools/icon/README.md.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const [src, concept, app] = process.argv.slice(2);
const read = (n) => fs.readFileSync(path.join(src, n), 'utf8');
const full = read(`${concept}-fg.svg`).replace(/<svg[^>]*>/, '');
const fgOnly = full;
const bgSvg = read(`${concept}.svg`); // background + foreground, cropped to the visible 72dp
const S = 1024;

// Pull the background (<defs> + first rect) out of the cropped file.
const bgPart = bgSvg.match(/<defs>[\s\S]*?<\/defs>\s*<rect[^>]*\/>/)[0];
const svg = (vb, body) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}" width="${S}" height="${S}">${body}</svg>`;
const fgBody = fgOnly.replace('</svg>', '');
const mono = fgBody.replace(/(fill|stroke)="#[0-9A-Fa-f]{6}"/g, '$1="#FFFFFF"');

const crop = (frac) => { const s = S * frac, o = (S - s) / 2; return `${o} ${o} ${s} ${s}`; };
const VIS = crop(2 / 3);   // what a launcher shows of the 108dp adaptive canvas
const TIGHT = crop(0.58);  // small Windows sizes: zoom in so the motif stays legible

async function main() {
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  async function png(svgText, px, out, radius = 0) {
    const uri = 'data:image/svg+xml;base64,' + Buffer.from(svgText).toString('base64');
    await page.setViewportSize({ width: px, height: px });
    await page.setContent(`<html><body style="margin:0;background:transparent">
      <img src="${uri}" style="display:block;width:${px}px;height:${px}px;border-radius:${radius * px}px"></body></html>`);
    await page.waitForFunction(() => document.images[0].complete);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await page.screenshot({ path: out, omitBackground: true });
  }

  const res = path.join(app, 'android/app/src/main/res');
  const dens = { mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4 };
  for (const [d, k] of Object.entries(dens)) {
    // Legacy launcher icon (pre-Android 8): rounded square, 48dp.
    await png(svg(VIS, bgPart + fgBody), Math.round(48 * k), `${res}/mipmap-${d}/ic_launcher.png`, 0.22);
    // Adaptive layers: full 108dp canvas.
    await png(svg(`0 0 ${S} ${S}`, bgPart), Math.round(108 * k), `${res}/mipmap-${d}/ic_launcher_background.png`);
    await png(svg(`0 0 ${S} ${S}`, fgBody), Math.round(108 * k), `${res}/mipmap-${d}/ic_launcher_foreground.png`);
    await png(svg(`0 0 ${S} ${S}`, mono), Math.round(108 * k), `${res}/mipmap-${d}/ic_launcher_monochrome.png`);
  }

  // Windows .ico: each size rendered on its own so small sizes stay crisp.
  const tmp = fs.mkdtempSync('/tmp/chipdeck-ico-');
  const sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256];
  const files = [];
  for (const px of sizes) {
    const f = path.join(tmp, `${px}.png`);
    await png(svg(px <= 32 ? TIGHT : VIS, bgPart + fgBody), px, f, px <= 32 ? 0.18 : 0.22);
    files.push(f);
  }
  // In-app logo and a 512 px PNG for docs/README.
  await png(svg(VIS, bgPart + fgBody), 512, path.join(app, 'assets/icon/chipdeck-512.png'), 0.22);
  await browser.close();

  execFileSync('python3', ['-I', '-c', `
import sys
from PIL import Image
files = sys.argv[2:]
imgs = [Image.open(f).convert('RGBA') for f in files]
big = imgs[-1]
big.save(sys.argv[1], format='ICO', sizes=[i.size for i in imgs], append_images=imgs[:-1])
`, path.join(app, 'windows/runner/resources/app_icon.ico'), ...files]);
  fs.copyFileSync(path.join(src, `${concept}-fg.svg`), path.join(app, 'assets/icon/chipdeck-foreground.svg'));
  fs.copyFileSync(path.join(src, `${concept}.svg`), path.join(app, 'assets/icon/chipdeck.svg'));
}
main().catch((e) => { console.error(e); process.exit(1); });
