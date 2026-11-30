// Example for the redesign skill: screenshots of an app's pages as its demo user.
//   node shots.mjs <baseUrl> <outDir> <label> <seedFile>
// <label> is "before" or "after" and prefixes every file name; "after" adds the
// interaction-state shots. ONLY=desktop-light,phone-light limits the viewports.
// The demo user's email and password are read from the project's seed script,
// not kept here. It signs in once and reuses that session for every viewport.
//
// This copy targets a nuxtinator host's sign-in form and a capture app's pages.
// To reuse it, change the routes and the steps (home, panel, tasks, …) and the
// two regular expressions that read the seed file. Needs `npm i playwright` and
// `npx playwright install chromium` in the folder it runs from.
import { chromium } from 'playwright'
import { mkdirSync, readFileSync } from 'node:fs'

const [base, outDir, label, seedFile] = process.argv.slice(2)
mkdirSync(outDir, { recursive: true })
const seed = readFileSync(seedFile, 'utf8')
const password = process.env.CAPTURE_SEED_PASSWORD || /CAPTURE_SEED_PASSWORD \|\| '([^']+)'/.exec(seed)[1]
const email = /const DEMO_EMAIL = '([^']+)'/.exec(seed)[1]

const browser = await chromium.launch()

// One sign-in for the whole run (the login endpoint is rate-limited); every
// viewport reuses its session.
let state = null
async function session(viewport, mode) {
  if (!state) {
    const first = await browser.newContext()
    const page = await first.newPage()
    await page.goto(`${base}/login`, { waitUntil: 'networkidle' })
    await page.getByPlaceholder('you@example.com').fill(email)
    await page.getByPlaceholder('Enter your password').fill(password)
    await page.getByRole('button', { name: 'Sign In' }).click()
    await page.waitForURL(u => !u.pathname.startsWith('/login'), { timeout: 30000 })
    state = await first.storageState()
    await first.close()
  }
  const context = await browser.newContext({ viewport, deviceScaleFactor: 2, colorScheme: mode, storageState: state })
  await context.addInitScript((m) => localStorage.setItem('nuxt-color-mode', m), mode)
  const page = await context.newPage()
  return { context, page }
}

async function settle(page) {
  await page.waitForLoadState('networkidle').catch(() => {})
  await page.evaluate(() => document.fonts.ready)
  await page.waitForTimeout(900)
}

async function shot(page, name) {
  await page.screenshot({ path: `${outDir}/${label}-${name}.png` })
  console.log('wrote', `${label}-${name}.png`)
}

async function run(viewport, mode, tag, steps) {
  const { context, page } = await session(viewport, mode)
  for (const step of steps) {
    try {
      await step(page, tag)
    } catch (err) {
      console.log('step failed:', tag, String(err).split('\n')[0])
    }
  }
  await context.close()
}

const home = async (page, tag) => {
  await page.goto(`${base}/capture`)
  await settle(page)
  await shot(page, `${tag}-home`)
}
const panel = async (page, tag) => {
  await page.getByRole('button', { name: /^Open (Flat white|Carbonara)/ }).first().click()
  await page.getByRole('dialog').waitFor()
  await settle(page)
  await shot(page, `${tag}-entry`)
  await page.keyboard.press('Escape')
}
const tasks = async (page, tag) => {
  await page.goto(`${base}/capture/tasks`)
  await settle(page)
  await shot(page, `${tag}-tasks`)
}
const chat = async (page, tag) => {
  await page.goto(`${base}/capture/chat`)
  await settle(page)
  await shot(page, `${tag}-chat`)
}

const reviews = async (page, tag) => {
  await page.goto(`${base}/capture/reviews`)
  await settle(page)
  await shot(page, `${tag}-reviews`)
}

const chipEditor = async (page, tag) => {
  await page.goto(`${base}/capture`)
  await settle(page)
  await page.getByRole('button', { name: /^Open (Flat white|Carbonara)/ }).first().click()
  await page.getByRole('dialog').waitFor()
  await settle(page)
  await page.getByRole('button', { name: /^(Amount|Price): / }).click()
  await page.waitForTimeout(600)
  await shot(page, `${tag}-chip-editor`)
  const input = page.locator('input[inputmode="decimal"]')
  await input.fill('5.25')
  await input.press('Enter')
  await page.waitForTimeout(900)
  await shot(page, `${tag}-saved-undo`)
  await page.getByRole('button', { name: 'Undo' }).click()
  await page.waitForTimeout(900)
  await page.keyboard.press('Escape')
}
const barResult = async (page, tag) => {
  await page.goto(`${base}/capture`)
  await settle(page)
  await page.getByRole('textbox', { name: 'Capture something, or ask' }).fill('Bought stamps for 3 dollars')
  await page.keyboard.press('Enter')
  const keep = page.getByRole('button', { name: 'Save as a note' })
  await keep.waitFor({ timeout: 8000 }).then(() => keep.click()).catch(() => {})
  // Wait for the entry to settle (filed, or saved without a filing).
  await page.getByText('Filing…').first().waitFor({ state: 'hidden', timeout: 40000 }).catch(() => {})
  await page.waitForTimeout(1500)
  await shot(page, `${tag}-bar-result`)
  // The test capture is removed again.
  const removed = await page.evaluate(async () => {
    const r = await fetch('/api/capture/entries?q=stamps&inbox=0').then(r => r.json())
    for (const e of r.entries) await fetch(`/api/capture/entries/${e.id}`, { method: 'DELETE' })
    return r.entries.length
  })
  console.log('removed test captures:', removed)
}

const desktop = { width: 1440, height: 900 }
const phone = { width: 390, height: 844 }
const only = process.env.ONLY
const after = label === 'after'
const jobs = [
  ['desktop-light', desktop, 'light', after ? [home, panel, tasks, chat, reviews, chipEditor, barResult] : [home, panel, tasks, chat]],
  ['desktop-dark', desktop, 'dark', [home, panel]],
  ['phone-light', phone, 'light', after ? [home, panel, tasks, chat] : [home, panel, tasks]],
  ['phone-dark', phone, 'dark', [home]]
]
for (const [tag, viewport, mode, steps] of jobs) {
  if (only && !only.split(',').includes(tag)) continue
  await run(viewport, mode, tag, steps)
}
await browser.close()
