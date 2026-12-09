const puppeteer=require('puppeteer-core');
(async()=>{
  const [,, w,h,out,hash,wait,dpr,js]=process.argv;
  const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--disable-gpu','--disable-component-update'],headless:'new'});
  const p=await b.newPage();
  await p.setViewport({width:+w,height:+h,deviceScaleFactor:+(dpr||1),isMobile:+w<700,hasTouch:+w<700});
  const errs=[];p.on('pageerror',e=>errs.push(String(e)));
  await p.goto('http://localhost:8765/index.html'+(hash||''),{waitUntil:'load'});
  await new Promise(r=>setTimeout(r,+wait||5000));
  if(js){await p.evaluate(js);await new Promise(r=>setTimeout(r,400))}
  await p.screenshot({path:out});
  console.log('errors:',errs.slice(0,5));
  await b.close();
})();
