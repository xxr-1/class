// Test the actual visualization in a fresh headless browser, isolated from user sessions.
const {chromium}=require('C:/Users/17292/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
  const page=await browser.newPage();
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  for(const theme of ['light','dark']){
   for(const width of [736,360]){
    await page.setViewportSize({width,height:850});await page.emulateMedia({colorScheme:theme,reducedMotion:'reduce'});
    await page.goto(pathToFileURL(path.resolve('.learning_work/kmeans-preview.html')).href);
    const frame=page.frames().find(f=>f!==page.mainFrame());
    await frame.locator('#ck-next').waitFor();
    for(const k of ['1','2','3','4']){
     await frame.locator('#ck-k').selectOption(k);
     let presses=0;
     while(await frame.locator('#ck-next').isEnabled()){
      if(++presses>70)throw Error('Did not converge');
      await frame.locator('#ck-next').click();
     }
     const data=await frame.locator('#carbon-kmeans-lesson').evaluate(e=>({...e.dataset,overflow:document.documentElement.scrollWidth>innerWidth+1}));
     if(data.overflow)throw Error('Horizontal overflow '+width);
     if(k==='2'&&(data.labels!=='[0,0,0,1,1,1]'||Math.abs(Number(data.sse)-4)>1e-8))throw Error('Wrong toy final result '+JSON.stringify(data));
     if(k==='2')await frame.locator('#carbon-kmeans-lesson').screenshot({path:`.learning_work/kmeans-${width}-${theme}.png`});
     await frame.locator('#ck-prev').click();
     if(!(await frame.locator('#ck-next').isEnabled()))throw Error('Back step failed');
    }
   }
  }
  if(errors.length)throw Error(errors.join('\n'));
  fs.writeFileSync('.learning_work/kmeans-visual-check.json',JSON.stringify({passed:true,widths:[736,360],themes:['light','dark'],K:[1,2,3,4],K2labels:[0,0,0,1,1,1],K2inertia:4},null,2));
  console.log('PASS: K=1..4, forward/backward, 736/360px, light/dark, no runtime errors or overflow.');
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
