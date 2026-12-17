// Browser smoke test: checks that Playwright's Chromium starts and the game page loads.
// Used by the Islo Machine build to verify the pre-installed browser.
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
  console.log(`OK: Chromium ${browser.version()} loaded "${title}"`);
} finally {
  await browser.close();
}
