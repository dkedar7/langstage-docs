// Drives the LangStage VS Code panel for the invoice-rounding gallery clip. Run it
// through record_invoice_rounding.py, which seeds the example, points this spec at a
// langstage-vscode checkout's webview harness, and encodes the video.
//
// The panel is the real webview bundle in the extension's test harness, driven through
// the real host logic (PanelSession) against the real sidecar running this example's
// agent: the same setup as the extension's own panel demo, with a real model.
import * as fs from 'fs';
import * as path from 'path';
import { expect, test, type Page } from '@playwright/test';

const EXT = process.env.GALLERY_VSCODE_EXT!; // <langstage-vscode>/extension
const WORKSPACE = process.env.GALLERY_WORKSPACE!; // the seeded copy of workspace/
const OUT = process.env.GALLERY_OUT!; // where the raw video and the timings go
const PROMPT = 'One of the invoice tests fails. Can you find out why and fix it?';
// Tall enough that the whole turn fits without scrolling the transcript.
const SIZE = { width: 560, height: 1100 };
const MODEL_TIMEOUT = 300_000;

// eslint-disable-next-line @typescript-eslint/no-var-requires
const { Relay } = require(path.join(EXT, 'test', 'harness', 'relay'));

/** The harness relay, on the example's workspace instead of a fresh temp dir. */
class GalleryRelay extends Relay {
  constructor(page: Page) {
    super(page, { agent: '../agent.py:graph' });
    (this as any).workspace = WORKSPACE;
  }
}

test('record the invoice-rounding clip', async ({ browser }) => {
  test.setTimeout(900_000);
  const context = await browser.newContext({
    viewport: SIZE,
    deviceScaleFactor: 1,
    recordVideo: { dir: path.join(OUT, 'video'), size: SIZE },
  });
  const t0 = Date.now();
  const now = () => (Date.now() - t0) / 1000;
  const segments: Array<[number, number | null, number]> = [];
  const shots = process.env.GALLERY_SHOTS;
  const page = await context.newPage();
  const shot = async (name: string) => {
    if (shots) await page.screenshot({ path: path.join(shots, `invoice-rounding-${name}.png`) });
  };
  const relay = new GalleryRelay(page);
  let approvals = 0;
  try {
    await relay.open();
    await expect(page.getByRole('status').filter({ hasText: 'Ready' })).toBeVisible({ timeout: 120_000 });
    await page.waitForTimeout(1200);
    await shot('0-ready');
    const startAt = now();

    const box = page.getByLabel('Message');
    await box.click();
    await box.pressSequentially(PROMPT, { delay: 45 });
    await page.waitForTimeout(400);
    await box.press('Enter');
    let fastFrom = now();
    segments.push([startAt, fastFrom, 1]);

    const approve = page.locator('button:not([disabled])', { hasText: /^Approve$/ });
    const stop = page.getByRole('button', { name: 'Stop' });
    await stop.waitFor({ timeout: 20_000 }).catch(() => undefined);
    for (;;) {
      await page.waitForFunction(
        () => {
          const btns = [...document.querySelectorAll('button')];
          const approve = btns.some((b) => b.textContent?.trim() === 'Approve' && !b.disabled);
          const stop = btns.some((b) => b.getAttribute('aria-label') === 'Stop' || b.textContent?.trim() === 'Stop');
          return approve || !stop;
        },
        undefined,
        { timeout: MODEL_TIMEOUT, polling: 250 },
      );
      if (await approve.count()) {
        await page.waitForTimeout(600);
        const cardAt = now();
        segments.push([fastFrom, cardAt, 3]);
        await approve.last().scrollIntoViewIfNeeded();
        await page.waitForTimeout(6500);
        approvals += 1;
        await shot(`1-approval-${approvals}`);
        await approve.last().hover();
        await page.waitForTimeout(500);
        await approve.last().click();
        await stop.waitFor({ timeout: 20_000 }).catch(() => undefined);
        fastFrom = now();
        segments.push([cardAt, fastFrom, 1]);
        continue;
      }
      // No Stop button: the turn ended (give a late frame a moment).
      await page.waitForTimeout(1500);
      if (!(await stop.count()) && !(await approve.count())) break;
    }
    const doneAt = now();
    segments.push([fastFrom, doneAt, 3]);
    await page.locator('.ls-msg-assistant').last().scrollIntoViewIfNeeded();
    await page.waitForTimeout(7000);
    await shot('2-answer');
    segments.push([doneAt, null, 1]);
  } finally {
    relay.close();
    await context.close();
  }
  const video = await page.video()!.path();
  fs.writeFileSync(
    path.join(OUT, 'timings.json'),
    JSON.stringify({ video, segments, approvals, frames: relay.frames().map((f: any) => f.type) }, null, 2),
  );
});
