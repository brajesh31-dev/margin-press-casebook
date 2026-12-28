// Actual local HTTP browser verification. Requires existing Chrome; no downloads.
import {spawn,spawnSync} from 'node:child_process';
import {createServer} from 'node:http';
import {readFile,mkdtemp,rm,readdir,stat} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {resolve,join,relative,extname} from 'node:path';
import assert from 'node:assert/strict';

const site=resolve(process.argv[2]||'site');
const content=JSON.parse(await readFile(new URL('../src/content.json',import.meta.url),'utf8'));
const prefix=new URL(content.base_url).pathname;
const chrome=process.env.BROWSER||'chromium';
const version=spawnSync(chrome,['--version'],{encoding:'utf8'});
assert.equal(version.status,0,'Existing Chrome required; no browser download performed. '+(version.stderr||version.error||''));
const type={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.svg':'image/svg+xml','.xml':'application/xml','.txt':'text/plain; charset=utf-8'};
const server=createServer(async(req,res)=>{
  try{
    const url=new URL(req.url,'http://localhost');
    if(!url.pathname.startsWith(prefix)||req.method!=='GET')throw Error('Invalid local request');
    const local=decodeURIComponent(url.pathname.slice(prefix.length));
    let path=resolve(site,local);
    if(path!==site&&!path.startsWith(site+'/'))throw Error('Path escape');
    let code=200;
    try{if((await stat(path)).isDirectory())path=join(path,'index.html');await stat(path)}
    catch{path=join(site,'404.html');code=404}
    if(url.pathname.endsWith('/favicon.ico')){res.writeHead(204);res.end();return}
    const body=await readFile(path);
    res.writeHead(code,{'Content-Type':type[extname(path)]||'application/octet-stream','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(body);
  }catch{res.writeHead(400);res.end()}
});
await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve)});
const origin='http://127.0.0.1:'+server.address().port,base=origin+prefix;
const profile=await mkdtemp(join(tmpdir(),'margin-press-browser-'));
const browser=spawn(chrome,['--headless','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let ws,id=0;const pending=new Map(),errors=[],external=[],badResponses=[],downloads=[];
const request=(method,params={})=>new Promise((resolve,reject)=>{const serial=++id;const timer=setTimeout(()=>{pending.delete(serial);reject(Error('CDP timeout '+method))},20000);pending.set(serial,{resolve,reject,timer});ws.send(JSON.stringify({id:serial,method,params}))});
// Runtime.evaluate is used only by fixed, authored expressions. Values such
// as DOM selectors, input text and route names are never interpolated into
// executable code: CDP passes them as structured call arguments.
const evaluate=async expression=>{const r=await request('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description??r.exceptionDetails.text);return r.result.value};
const operations=Object.freeze({
  ready:'function(pathname){return document.readyState==="complete"&&location.pathname===pathname}',
  clickPoint:'function(selector){const el=document.querySelector(selector);if(!el||el.hidden)throw Error("Missing visible click target");el.scrollIntoView({block:"center",behavior:"instant"});const r=el.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}}',
  enter:'function(selector,value){const el=document.querySelector(selector);if(!el)throw Error("Missing input target");el.value=value;el.dispatchEvent(new Event("input",{bubbles:true}));el.dispatchEvent(new Event("change",{bubbles:true}))}'
});
async function invoke(operation,...values){
  assert.ok(Object.hasOwn(operations,operation),'Unknown fixed browser operation');
  const global=await request('Runtime.evaluate',{expression:'globalThis'});
  const objectId=global.result.objectId;
  assert.ok(objectId,'Browser global object unavailable');
  try{
    const r=await request('Runtime.callFunctionOn',{objectId,functionDeclaration:operations[operation],arguments:values.map(value=>({value})),awaitPromise:true,returnByValue:true});
    if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description??r.exceptionDetails.text);
    return r.result.value;
  }finally{await request('Runtime.releaseObject',{objectId})}
}
const wait=async(fn,message)=>{for(let n=0;n<100;n++){if(await fn())return;await sleep(40)}throw Error(message)};
async function viewport(width,reduced){
  await request('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
  await request('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:reduced?'reduce':'no-preference'}]});
}
async function navigate(path){
  await request('Page.navigate',{url:base+path});
  const pathname=new URL(base+path).pathname;
  await wait(async()=>await invoke('ready',pathname), 'Page load timeout: '+path);
}
async function click(selector){
  const pt=await invoke('clickPoint',selector);
  await request('Input.dispatchMouseEvent',{type:'mousePressed',x:pt.x,y:pt.y,button:'left',buttons:1,clickCount:1});
  await request('Input.dispatchMouseEvent',{type:'mouseReleased',x:pt.x,y:pt.y,button:'left',buttons:0,clickCount:1});
}
async function enter(selector,value){
  await invoke('enter',selector,value);
}
async function key(key,code=key){
  await request('Input.dispatchKeyEvent',{type:'rawKeyDown',key,code});
  await request('Input.dispatchKeyEvent',{type:'keyUp',key,code});
}
try{
  let port;
  for(let i=0;i<100;i++){try{port=(await readFile(join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];break}catch{if(browser.exitCode!==null)break;await sleep(100)}}
  assert.ok(port,'Existing Chrome did not start; no installer was attempted');
  let target;for(let i=0;i<100;i++){try{target=(await(await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(t=>t.type==='page');if(target)break}catch{}await sleep(100)}
  assert.ok(target?.webSocketDebuggerUrl,'No browser debugging target');
  ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true})});
  ws.addEventListener('message',e=>{
    const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(p){clearTimeout(p.timer);pending.delete(m.id);m.error?p.reject(Error(m.error.message)):p.resolve(m.result)}return}
    if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails?.exception?.description??m.params.exceptionDetails?.text);
    if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error')errors.push(m.params.args.map(x=>x.value??x.description).join(' '));
    if(m.method==='Network.requestWillBeSent'){const u=m.params.request.url;if(!u.startsWith(base)&&u!=='about:blank'&&!u.startsWith('data:'))external.push(u)}
    if(m.method==='Network.responseReceived'&&m.params.response.status>=400&&!m.params.response.url.endsWith('/favicon.ico')&&!m.params.response.url.endsWith('/missing-sample-route/'))badResponses.push(m.params.response.url+' '+m.params.response.status);
    if(m.method==='Page.downloadWillBegin'||m.method==='Browser.downloadWillBegin')downloads.push(m.params.url);
  });
  for(const domain of ['Page','Runtime','Network'])await request(domain+'.enable');
  await request('Browser.setDownloadBehavior',{behavior:'deny',eventsEnabled:true});
  const pages=['','work/',...content.projects.map(p=>'work/'+p.slug+'/'),'studio/','notes/',...content.notes.map(n=>'notes/'+n.slug+'/'),'contact/','privacy/','404.html'];
  let combinations=0;
  for(const width of [930,390,320])for(const reduced of [false,true]){
    await viewport(width,reduced);
    for(const path of pages){
      await navigate(path);
      const report=await evaluate(`(async()=>{for(const i of document.images)i.loading='eager';const imgs=await Promise.all([...document.images].map(async i=>{try{await i.decode();return i.naturalWidth>0}catch{return false}}));return {width:innerWidth,scroll:document.documentElement.scrollWidth,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,images:imgs.every(Boolean),h1:document.querySelectorAll('h1').length,main:!!document.querySelector('main#main')}})()`);
      assert.equal(report.width,width,path);assert.ok(report.scroll<=width+1,'Horizontal overflow '+path+' @'+width+' '+report.scroll);
      assert.equal(report.reduced,reduced);assert.ok(report.images&&report.main&&report.h1===1,path+' entrypoint');
      combinations++;
    }
  }
  // Work list: real pointer category, actual filter intersection, empty reset, deep links.
  await viewport(930,false);await navigate('work/');
  const count=()=>evaluate("document.querySelector('#work-count').textContent");
  assert.equal(await count(),'4 of 4 projects');
  await click('[data-category="Digital"]');assert.equal(await count(),'1 of 4 projects');
  assert.equal(await evaluate("document.querySelector('[data-project]:not([hidden]) h3').textContent"),'Vela Fieldwork');
  await enter('#work-search','morrow');assert.equal(await count(),'0 of 4 projects');assert.equal(await evaluate("document.querySelector('#work-empty').hidden"),false);
  assert.match(await evaluate('location.search'),/category=Digital/);assert.match(await evaluate('location.search'),/q=morrow/);
  await click('[data-clear-work]');assert.equal(await count(),'4 of 4 projects');assert.equal(await evaluate('document.activeElement.id'),'work-search');
  await navigate('work/?category=Identity&q=loom');assert.equal(await count(),'1 of 4 projects');
  assert.equal(await evaluate("document.querySelector('[data-project]:not([hidden]) h3').textContent"),'Loom House');
  // Every case: deep-link to second stage; keyboard End/Home; click navigation.
  for(const p of content.projects){
    await navigate('work/'+p.slug+'/?stage='+p.stages[1].key);
    assert.equal(await evaluate("document.querySelector('[role=tab][aria-selected=true]').dataset.stageTab"),p.stages[1].key);
    await evaluate("document.querySelector('[role=tab][aria-selected=true]').focus()");await key('End');
    assert.equal(await evaluate("document.querySelector('[role=tab][aria-selected=true]').dataset.stageTab"),p.stages.at(-1).key);
    assert.equal(await evaluate("document.querySelector('[data-stage-next]').disabled"),true);
    await key('Home');assert.equal(await evaluate("document.querySelector('[data-stage-prev]').disabled"),true);
    assert.equal(await evaluate("document.querySelector('[role=tab][aria-selected=true]').dataset.stageTab"),p.stages[0].key);
    await click('[data-stage-next]');assert.equal(await evaluate("document.querySelector('[role=tab][aria-selected=true]').dataset.stageTab"),p.stages[1].key);
    assert.equal(await evaluate("document.querySelectorAll('[role=tabpanel]:not([hidden])').length"),1);
    await click('[data-stage-prev]');assert.equal(await evaluate("document.querySelector('[role=tab][aria-selected=true]').dataset.stageTab"),p.stages[0].key);
  }
  // Local-only project builder: HTML-looking sample remains text, clear resets.
  await navigate('contact/');
  await enter('#brief-project','<b>Fictional sample</b>');await enter('#brief-details','A local preview test.');
  await click('form[data-brief-form] button[type=submit]');
  assert.match(await evaluate("document.querySelector('#brief-preview').textContent"),/<b>Fictional sample<\/b>/);
  assert.equal(await evaluate("document.querySelector('#brief-preview').querySelectorAll('b').length"),0);
  assert.equal(await evaluate('localStorage.getItem("brief")'),null);
  assert.match(await evaluate("document.querySelector('#brief-result').textContent"),/nothing was sent or stored/i);
  await click('[data-clear-brief]');assert.equal(await evaluate("document.querySelector('#brief-project').value"),'');
  assert.match(await evaluate("document.querySelector('#brief-preview').textContent"),/appears here/);
  // Responsive navigation and Escape; dark preference across pages.
  await viewport(390,true);await navigate('');
  await click('[data-nav-toggle]');assert.equal(await evaluate("document.querySelector('[data-nav-toggle]').getAttribute('aria-expanded')"),'true');
  await key('Escape');assert.equal(await evaluate("document.querySelector('[data-nav-toggle]').getAttribute('aria-expanded')"),'false');
  assert.equal(await evaluate("document.activeElement.hasAttribute('data-nav-toggle')"),true);
  await click('[data-theme-toggle]');assert.equal(await evaluate('document.documentElement.dataset.theme'),'dark');
  await navigate('studio/');assert.equal(await evaluate('document.documentElement.dataset.theme'),'dark');
  await click('[data-theme-toggle]');assert.equal(await evaluate('document.documentElement.dataset.theme'),'light');
  await navigate('missing-sample-route/');assert.match(await evaluate("document.querySelector('h1').textContent"),/Off the page/);
  assert.deepEqual(downloads,[],'No actual file downloads');assert.deepEqual(external,[],'No external network');assert.deepEqual(badResponses,[],'No missing resources');assert.deepEqual(errors,[],'No runtime errors');
  console.log('PASS '+combinations+' actual route × viewport × motion browser checks; work filter/deep links, all case stage keyboard/controls, local brief sanitisation/reset, mobile menu, theme persistence, 404, no downloads/external requests/page errors.');
}finally{
  ws?.close();browser.kill('SIGTERM');
  await new Promise(r=>{if(browser.exitCode!==null)r();else{browser.once('exit',r);setTimeout(r,2000)}});
  await sleep(200);await rm(profile,{recursive:true,force:true,maxRetries:8,retryDelay:100});
  await new Promise(r=>server.close(r));
}
