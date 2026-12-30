const fs = require('node:fs/promises');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { chromium } = require('/opt/homebrew/lib/node_modules/playwright');

const base = process.env.SITE_URL || 'http://127.0.0.1:4403/';
const outDir = __dirname;
const errors = [];
const violations = [];
const axeStates = [];
const checks = [];
async function check(name, fn) {
  try { checks.push({ name, passed: true, detail: (await fn()) || '' }); }
  catch (error) { checks.push({ name, passed: false, detail: String(error) }); }
}
async function open(browser, viewport, colorScheme = 'light', reducedMotion = 'no-preference') {
  const context = await browser.newContext({ viewport, colorScheme, reducedMotion, acceptDownloads: true });
  const page = await context.newPage();
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(base, { waitUntil: 'networkidle' });
  await page.locator('#app[data-ready]').waitFor();
  return { context, page };
}
async function axe(page, label) {
  axeStates.push(label);
  await page.addScriptTag({ path: '/tmp/axe.min.js' });
  const found = await page.evaluate(async () => {
    const r = await window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } });
    return r.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length }));
  });
  if (found.length) violations.push({ label, found });
  if (found.length) throw new Error(JSON.stringify(found));
}
async function main() {
  const browser = await chromium.launch({ headless: true });
  try {
    const desktop = await open(browser, { width: 1440, height: 1000 });
    await check('desktop result and custom study figure render', async () => {
      const text = await desktop.page.locator('#first-h').innerText();
      if (!text.includes('100 tasks')) throw new Error('100-task result heading missing');
      if (await desktop.page.locator('.saved svg').count() !== 1) throw new Error('Saved survivor staircase missing');
      await desktop.page.screenshot({ path: path.join(outDir, 'desktop-home.png'), fullPage: true });
      return `width ${await desktop.page.locator('body').evaluate(e => e.scrollWidth)}`;
    });
    await axe(desktop.page, 'desktop default');
    await check('keyboard skip link is the first focus stop', async () => {
      await desktop.page.keyboard.press('Tab');
      if (await desktop.page.evaluate(() => document.activeElement?.textContent?.trim()) !== 'Skip to content') throw new Error('Skip link did not receive first focus');
    });
    await check('first-screen link opens task 1 in the case bench', async () => {
      await desktop.page.locator('#open-saved').click();
      if (!(await desktop.page.locator('#evidence-h').innerText()).includes('Task 1')) throw new Error('Task 1 did not open');
    });
    await check('task selector updates the case card', async () => {
      await desktop.page.locator('#task').selectOption('3');
      if (!(await desktop.page.locator('#evidence-h').innerText()).includes('Task 3')) throw new Error('Task 3 not selected');
    });
    await axe(desktop.page, 'task 3 selected');
    await check('next and previous move through tasks', async () => {
      await desktop.page.locator('#next').click();
      if (!(await desktop.page.locator('#evidence-h').innerText()).includes('Task 4')) throw new Error('Next did not select task 4');
      await desktop.page.locator('#prev').click();
      if (!(await desktop.page.locator('#evidence-h').innerText()).includes('Task 3')) throw new Error('Previous did not return to task 3');
    });
    await check('comparison selector changes policy and difference', async () => {
      await desktop.page.locator('#compare').selectOption('entropy_global');
      if (!(await desktop.page.locator('#difference').innerText()).includes('global entropy')) throw new Error('Comparison policy did not change');
    });
    await axe(desktop.page, 'global entropy comparison');
    await check('question playback can step forward and back', async () => {
      await desktop.page.locator('#back').click();
      if (!(await desktop.page.locator('#playstate').innerText()).startsWith('Paused')) throw new Error('Back did not pause');
      await desktop.page.locator('#fwd').click();
      if (!(await desktop.page.locator('#playstate').innerText()).startsWith('Paused')) throw new Error('Next question did not pause');
    });
    await check('question playback runs through the selected trace', async () => {
      for (let i = 0; i < 4; i++) await desktop.page.locator('#back').click();
      if (!(await desktop.page.locator('#playstate').innerText()).includes('0 of 4')) throw new Error('Playback did not reset to the first question');
      await desktop.page.locator('#play').click();
      await desktop.page.waitForFunction(() => document.querySelector('#playstate')?.textContent?.startsWith('Done'), null, { timeout: 6000 });
    });
    await check('policy disclosure expands', async () => {
      await desktop.page.locator('summary').filter({ hasText: 'The test, the decision rule, setup and power' }).click();
      if (!(await desktop.page.locator('details[open]').count())) throw new Error('Disclosure did not open');
    });
    await check('case-card export passes the saved-data checker', async () => {
      await desktop.page.locator('#compare').selectOption('random');
      await desktop.page.locator('.picks-box summary').click();
      if (!(await desktop.page.locator('.picks-box[open]').count())) throw new Error('Random-run details did not open');
      const downloadPromise = desktop.page.waitForEvent('download');
      await desktop.page.locator('#export').click();
      const download = await downloadPromise;
      const file = path.join(outDir, 'case-card-export.json');
      await download.saveAs(file);
      const result = spawnSync('python3', ['tools/check_export.py', file], { cwd: path.resolve(outDir, '../..'), encoding: 'utf8' });
      if (result.status !== 0) throw new Error(result.stderr || result.stdout);
      return result.stdout.trim();
    });

    const phone = await open(browser, { width: 390, height: 844 });
    await check('390px phone has no page overflow and screenshot renders', async () => {
      const width = await phone.page.evaluate(() => ({ body: document.body.scrollWidth, viewport: innerWidth }));
      if (width.body > width.viewport) throw new Error(JSON.stringify(width));
      await phone.page.screenshot({ path: path.join(outDir, 'phone-home.png'), fullPage: true });
      return JSON.stringify(width);
    });
    await axe(phone.page, 'phone default');
    await check('phone at 250 percent text stays inside the viewport', async () => {
      await phone.page.evaluate(() => document.documentElement.style.fontSize = '250%');
      const width = await phone.page.evaluate(() => ({ body: document.body.scrollWidth, viewport: innerWidth, height: document.body.scrollHeight }));
      if (width.body > width.viewport) throw new Error(JSON.stringify(width));
      await phone.page.screenshot({ path: path.join(outDir, 'phone-text-250.png'), fullPage: true });
      return JSON.stringify(width);
    });
    await phone.context.close();

    const tablet = await open(browser, { width: 768, height: 1024 });
    await check('768px tablet has no page overflow', async () => {
      const width = await tablet.page.evaluate(() => ({ body: document.body.scrollWidth, viewport: innerWidth }));
      if (width.body > width.viewport) throw new Error(JSON.stringify(width));
      return JSON.stringify(width);
    });
    await axe(tablet.page, 'tablet default');
    await check('tablet at 200 percent text stays inside the viewport', async () => {
      await tablet.page.evaluate(() => document.documentElement.style.fontSize = '200%');
      const width = await tablet.page.evaluate(() => ({ body: document.body.scrollWidth, viewport: innerWidth, height: document.body.scrollHeight }));
      if (width.body > width.viewport) throw new Error(JSON.stringify(width));
      await tablet.page.screenshot({ path: path.join(outDir, 'tablet-text-200.png'), fullPage: true });
      return JSON.stringify(width);
    });
    await tablet.context.close();

    const dark = await open(browser, { width: 1280, height: 900 }, 'dark');
    await axe(dark.page, 'dark scheme');
    await dark.context.close();
    const reduced = await open(browser, { width: 390, height: 844 }, 'light', 'reduce');
    await check('reduced motion keeps the case static', async () => {
      if (await reduced.page.locator('#play').isVisible()) throw new Error('Play button visible with reduced motion');
    });
    await axe(reduced.page, 'reduced motion');
    await reduced.context.close();

    const failure = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    let requests = 0;
    await failure.route('**/data.json', route => ++requests === 1 ? route.abort() : route.continue());
    await failure.goto(base, { waitUntil: 'networkidle' });
    await check('temporary data failure shows retry and recovers', async () => {
      if (!(await failure.locator('#error').isVisible())) throw new Error('Error state missing');
      await failure.locator('#retry').click();
      await failure.locator('#app[data-ready]').waitFor();
      if (await failure.locator('#error').isVisible()) throw new Error('Retry did not recover');
    });
    await axe(failure, 'retry recovered');
    await failure.close();
    const missing = await browser.newPage({ viewport: { width: 390, height: 844 } });
    await missing.goto(new URL('404.html', base).toString(), { waitUntil: 'networkidle' });
    await check('custom 404 has an explanatory heading', async () => {
      if (!(await missing.locator('h1').innerText()).toLowerCase().includes('not found')) throw new Error('404 heading missing');
    });
    await axe(missing, '404 page');
    const report = { createdAt: new Date().toISOString(), url: base, checks, axeStates, browserErrors: errors, axeViolations: violations };
    await fs.writeFile(path.join(outDir, 'results.json'), `${JSON.stringify(report, null, 2)}\n`);
    console.log(JSON.stringify({ checks: checks.length, passed: checks.filter(c => c.passed).length, failed: checks.filter(c => !c.passed), axeStates: axeStates.length, browserErrors: errors, axeViolations: violations }, null, 2));
    if (checks.some(c => !c.passed) || errors.length || violations.length) process.exitCode = 1;
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
