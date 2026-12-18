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
      assert.equal(await page.locator('#play').count(),0);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'home overflow at '+width);
      for(const [name,total] of [['Sequential','2'],['Interleaved','1']]){
        await page.getByRole('button',{name}).click();
        assert.equal(await page.locator('.counts text').last().textContent(),total);
        assert.match(await page.locator('#outcome').textContent(),new RegExp('got '+total));
      }
      await page.locator('#research h3 a[href="humaneval.html"]').click();
      await page.waitForURL('**/humaneval.html');
      for (const id of ['threshold','order','precision','ties']) {
        await page.locator('.cases a[href="#'+id+'"]').click();
        assert.equal(new URL(page.url()).hash,'#'+id);
      }
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'HumanEval overflow at '+width);
      assert.equal(await page.locator('#order a[download]').getAttribute('href'),'order_check.py');
      await page.locator('#order a[href="index.html#services"]').click();
      await page.waitForURL('**/index.html#services');
      assert.match(await page.locator('#services a[href^="mailto:"]').getAttribute('href'),/^mailto:kassaplayz@gmail\.com\?/);
      await page.locator('#research h3 a[href="music-harmony.html"]').click();
      await page.waitForURL('**/music-harmony.html');
      if(width===1280) await page.screenshot({path:path.join(require('node:os').tmpdir(),'tb-article.jpg'),quality:88});
      await page.locator('#play').click();
      await page.getByRole('button',{name:'0',exact:true}).click();
      assert.equal(await page.locator('#result').textContent(),'13/13');
      await page.getByRole('button',{name:'1',exact:true}).click();
      assert.equal(await page.locator('#result').textContent(),'12/13');
      await page.locator('#play:enabled').waitFor({timeout:5000});
      if(width>520) {
        await page.locator('nav a[href="#results"]').click();
        assert.equal(new URL(page.url()).hash,'#results');
      }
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

      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow at '+width);
      await page.locator('.contact').click();
      assert.equal(new URL(page.url()).hash,'#contact');
      assert.match(await page.locator('#contact a').getAttribute('href'),/^mailto:kassaplayz@gmail\.com\?/);
      await page.locator('.brand').click();
      await page.waitForURL('**/index.html');
      assert.deepEqual(errors,[]);
      console.log(width,'passed');
      await page.close();
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
