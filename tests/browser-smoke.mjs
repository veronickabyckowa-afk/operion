// Test the published browser variant, including responsive layout and navigation.
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { readFile, mkdir } from 'node:fs/promises';
import { resolve, extname } from 'node:path';
import assert from 'node:assert/strict';
const root=resolve('_site'), types={'.html':'text/html','.js':'application/javascript','.css':'text/css'};
const server=createServer(async(req,res)=>{
  const file=resolve(root,'.'+(req.url==='/'?'/index.html':req.url.split('?')[0]));
  if(!file.startsWith(root+'/')) {res.writeHead(403);res.end();return}
  try{res.writeHead(200,{'Content-Type':types[extname(file)]||'application/octet-stream'});res.end(await readFile(file))}
  catch{res.writeHead(404);res.end()}
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const url='http://127.0.0.1:'+server.address().port;
await mkdir('previews',{recursive:true});
let browser;
try{
  browser=await chromium.launch({headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url);
  await page.locator('#login').waitFor({state:'visible'});
  await page.screenshot({path:'previews/login.png',fullPage:true});
  await page.locator('#demo-login').click();
  await page.locator('.overview-spread').waitFor();
  assert.equal(await page.locator('.shortage-row').count(),3);
  await page.screenshot({path:'previews/overview.png',fullPage:true});
  await page.locator('[data-go="inventory"]').click();
  await page.locator('#forecast').waitFor();
  await page.locator('#forecast button').click();
  await page.locator('#result .chart').waitFor();
  await page.locator('[data-page="tickets"]').click();
  await page.locator('#ticket input[name="title"]').fill('Проверочная заявка');
  await page.locator('#ticket button').click();
  await page.getByText('Проверочная заявка',{exact:true}).waitFor();
  await page.locator('[data-ticket]').first().selectOption('Done');
  await page.waitForFunction(()=>document.querySelector('[data-ticket]')?.value==='Done');
  for(const [section,selector] of [['quality','#quality'],['knowledge','#ask'],['evaluation','#eval'],['audit','table']]){
    await page.locator('[data-page="'+section+'"]').click();
    await page.locator(selector).waitFor();
  }
  await page.locator('[data-page="quality"]').click();
  await page.locator('#quality button').click();
  await page.locator('#result img.dial').waitFor();
  await page.screenshot({path:'previews/quality.png',fullPage:true});
  await page.locator('[data-page="overview"]').click();
  await page.locator('.overview-spread').waitFor();
  await page.setViewportSize({width:390,height:844});
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),'mobile viewport overflow');
  await page.screenshot({path:'previews/mobile.png',fullPage:true});
  await page.locator('#logout').click();
  await page.locator('#login').waitFor({state:'visible'});
  assert.deepEqual(errors,[]);
  console.log('Browser smoke test passed: login, overview, forecast, tickets, seven routes, quality and mobile layout.');
}finally{await browser?.close();await new Promise(r=>server.close(r))}
