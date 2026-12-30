import { chromium } from 'playwright-core';
import assert from 'node:assert/strict';

const browser = await chromium.launch({ channel: 'chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  const page = await browser.newPage({ viewport: { width: 1080, height: 608 } });
  const errors = [];
  page.on('pageerror', err => errors.push(err.stack));
  await page.goto(process.argv[2] || 'http://localhost:5173');
  await page.evaluate(() => { __reyn.ent.faux = true; __reyn.P.reg.qualite = 'moyenne'; });
  await page.click('#be');
  await page.click('#dp');
  await page.waitForFunction(() => __reyn.jeu.vm && __reyn.jeu.s?.m.ph === 'jeu' && __reyn.jeu.am.Fusil, null, { timeout: 90000 });
  const state = () => page.evaluate(() => {
    const j = __reyn.jeu;
    return { x: j.mv.x, ammo: j.am.Fusil.c, triangles: j.r.info.render.triangles };
  });
  const start = await state();
  await page.keyboard.down('KeyW');
  await page.mouse.down();
  await page.waitForFunction(x => __reyn.jeu.mv.x > x + .3 && __reyn.jeu.am.Fusil.c < 30, start.x);
  await page.mouse.up();
  await page.keyboard.up('KeyW');
  const end = await state();
  console.log({ start, end });
  assert.ok(end.triangles > 0 && end.ammo < start.ammo);
  await page.keyboard.press('KeyR');
  await page.waitForFunction(() => __reyn.jeu.am.Fusil.c === 30, null, { timeout: 60000 });
  if (process.env.REYN_CAPTURE) await page.screenshot({ path: process.env.REYN_CAPTURE });
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
