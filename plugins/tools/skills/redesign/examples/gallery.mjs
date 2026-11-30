// Example for the redesign skill: screenshot every sketch in light and dark, and lay them out as one gallery page.
//   node gallery.mjs <light html dir> <dark html dir> <out dir> [names.json]
// Both dirs hold the same file names (one per direction). Writes <name>-light.png, <name>-dark.png and
// gallery.html into <out dir>. names.json maps a file name (without .html) to the card name shown to the user.
// Needs `npm i playwright` and `npx playwright install chromium` in the folder it runs from.
import { chromium } from 'playwright'
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

const [lightDir, darkDir, outDir, namesFile] = process.argv.slice(2).map((p) => p && resolve(p))
mkdirSync(outDir, { recursive: true })
const names = namesFile ? JSON.parse(readFileSync(namesFile, 'utf8')) : {}
const ids = readdirSync(lightDir).filter((f) => f.endsWith('.html')).map((f) => f.slice(0, -5))

const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } })
for (const id of ids) {
  for (const [mode, dir] of [['light', lightDir], ['dark', darkDir]]) {
    await page.goto(`file://${dir}/${id}.html`, { waitUntil: 'networkidle' })
    await page.evaluate(() => document.fonts.ready)
    await page.screenshot({ path: `${outDir}/${id}-${mode}.png` })
  }
  console.log('shot', id)
}
await browser.close()

const rows = ids.map((id) => `<section><h2>${names[id] ?? id}</h2><div class="pair">
<figure><a href="${id}-light.png"><img src="${id}-light.png" alt="${names[id] ?? id}, light"></a><figcaption>Light</figcaption></figure>
<figure><a href="${id}-dark.png"><img src="${id}-dark.png" alt="${names[id] ?? id}, dark"></a><figcaption>Dark</figcaption></figure></div></section>`).join('\n')
writeFileSync(`${outDir}/gallery.html`, `<!doctype html><html><head><meta charset="utf-8"><title>Directions, light and dark</title>
<style>body{margin:0;padding:24px 32px;font:15px/1.4 system-ui,sans-serif;background:#f4f4f2;color:#1b1b1b}h1{font-size:20px;margin:0 0 16px}
h2{font-size:17px;margin:28px 0 10px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}figure{margin:0}
img{width:100%;display:block;border:1px solid #0002;border-radius:6px}figcaption{font-size:13px;color:#666;margin-top:4px}</style></head>
<body><h1>Directions, light and dark</h1>${rows}</body></html>`)
console.log('wrote', `${outDir}/gallery.html`)
