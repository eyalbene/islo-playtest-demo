// Browser smoke test: checks that Playwright's Chromium starts, the game page loads,
// and the QA debug shortcut (?lang=..&screen=..) works. Used by the Islo Machine build and CI.
import { chromium } from 'playwright';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const gameUrl = pathToFileURL(path.join(root, 'game', 'index.html')).href;

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1100, height: 700 } });
  await page.goto(gameUrl);
  const title = await page.title();
  const hasCanvas = await page.locator('canvas').count();
  if (!title.includes('Harbor Courier') || hasCanvas < 1) {
    throw new Error(`Unexpected page: title="${title}", canvas=${hasCanvas}`);
  }
  const build = await page.evaluate(() => window.__game.build);

  await page.goto(gameUrl + '?lang=de&screen=pause');
  const state = await page.evaluate(() => window.__game.state);
  const lang = await page.evaluate(() => window.__game.lang);
  if (state !== 'paused' || lang !== 'de') {
    throw new Error(`QA debug shortcut not working: state="${state}", lang="${lang}" (expected paused, de)`);
  }
  await page.goto(gameUrl + '?screen=hud&tile=5,5');
  const tile = await page.evaluate(() => [window.__game.player.tileC, window.__game.player.tileR].join(','));
  if (tile !== '5,5') throw new Error(`QA tile shortcut not working: player at ${tile} (expected 5,5)`);
  console.log(`OK: Chromium ${browser.version()} loaded "${title}", build ${build}, debug shortcuts work`);
} finally {
  await browser.close();
}
