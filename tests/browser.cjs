const {chromium} = require('playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({channel:'chrome', headless:true});
  try {
    for (const width of [1280,390,320,768,810,1024]){
      const page=await browser.newPage({viewport:{width,height:850},offline:true,reducedMotion:'reduce'});
      const errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      await page.goto(pathToFileURL(path.resolve('docs/index.html')).href);
      if (width===1280 || width===390) await page.screenshot({path:path.join(require('node:os').tmpdir(),width===1280?'tb-desktop.jpg':'tb-mobile.jpg'),quality:86});
      await page.locator('.hero .btn').click();
      assert.equal(new URL(page.url()).hash,'#study');
      const grades = require('../docs/evidence/grades.json');
      const cases = ['reference','corrected','alternative','wrong','all99'];
      const grid = await page.locator('.results > table tbody tr').evaluateAll(rows =>
        rows.map(row=>Array.from(row.querySelectorAll('td'),cell=>cell.textContent)));
      const expected = cases.map(name=>['released','proposed'].map(grader=>{
        const r=grades.find(g=>g.grader===grader && g.control===name);
        return Object.values(r.checks).filter(x=>x==='passed').length+'/13';
      }));
      assert.deepEqual(grid,expected);
      for(const summary of await page.locator('summary').all()) await summary.click();
      assert.equal(await page.locator('details[open]').count(),2);
      assert.equal(await page.locator('#lines path').count(),45);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow at '+width);
      await page.locator('.contact').click();
      assert.equal(new URL(page.url()).hash,'#contact');
      assert.match(await page.locator('#contact .btn').getAttribute('href'),/^mailto:kassaplayz@gmail\.com\?/);
      assert.deepEqual(errors,[]);
      console.log(width,'passed');
      await page.close();
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
