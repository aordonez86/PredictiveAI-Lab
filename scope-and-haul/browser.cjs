const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');

async function run() {
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(6000);
    await page.goto('http://127.0.0.1:8177/');
    await page.click('#bid summary');
    await page.click('#auction button');
    assert.match(await page.innerText('#offers'), /6% off/);
    await page.fill('[name=id]', 'Job1');
    await page.fill('[name=client]', 'Demo');
    await page.fill('[name=supplier]', 'Supply');
    await page.click('#accept');
    await page.fill('[name=cost]', '240');
    await page.fill('[name=charge]', '320');
    await page.fill('[name=days]', '2');
    await page.click('#proposal button');
    await page.click('#approve');
    await page.waitForFunction(() => document.querySelector('#total').textContent.includes('4,786.67'));
    await page.fill('[name=ref]', 'T1');
    await page.fill('[name=amount]', '100');
    await page.click('#payment button');
    await page.waitForFunction(() => document.querySelector('#receipts').textContent.includes('4,686.67'));
    await page.reload();
    await page.waitForSelector('#receipts');
    assert.match(await page.innerText('#receipts'), /4,686.67/);
    assert.match(await page.innerText('#review'), /approved/);
    await page.goto('http://127.0.0.1:8177/materials.html');
    await page.waitForSelector('#bom-rows tr');
    assert.match(await page.innerText('#plan-summary'), /BATHROOM/);
    assert.match(await page.innerText('#bom-rows'), /Shower waterproofing system/);
    await page.click('#demo-prices');
    await page.waitForFunction(() => document.querySelector('#offer-rows').textContent.includes('SYNTHETIC DEMO'));
    assert.match(await page.innerText('#quote-summary'), /Known material subtotal/);
    await page.goto('http://127.0.0.1:8177/');
    if (process.env.SCOPE_TOKEN) {
      await page.click('#desk summary');
      await page.fill('#token', process.env.SCOPE_TOKEN);
      await page.click('#upload');
      await page.waitForFunction(() => document.querySelector('#feedback').textContent.includes('v1'));
      const second = await browser.newPage({ viewport: { width: 390, height: 844 } });
      await second.goto('http://127.0.0.1:8177/');
      await second.click('#desk summary');
      await second.fill('#token', process.env.SCOPE_TOKEN);
      await Promise.all([second.waitForEvent('load'), second.click('#pull')]);
      await second.waitForFunction(() => document.querySelector('#jobs').options.length === 2);
      assert.match(await second.innerText('#overview'), /4,686.67/);
    }
    await page.emulateMedia({media:'print'});
    assert.equal(await page.isVisible('#review'), false);
    assert.equal(await page.isVisible('#total'), true);
  } finally {
    await browser.close();
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });

