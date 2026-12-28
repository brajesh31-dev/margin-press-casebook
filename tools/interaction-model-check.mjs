// Small synthetic DOM contract check for the actual app.js entry point.
// Not a browser/visual/a11y conformance check; hosted CDP remains required.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
const source=await readFile(new URL('../src/app.js',import.meta.url),'utf8');
class Element {
  constructor(dataset={}){this.dataset={...dataset};this.attributes={};this.listeners={};this.hidden=false;this.disabled=false;this.value='';this.textContent='';this.tabIndex=0;this.focused=false}
  setAttribute(key,value){this.attributes[key]=String(value)}
  getAttribute(key){return this.attributes[key]??null}
  addEventListener(type,fn){(this.listeners[type]??=[]).push(fn)}
  dispatch(type,extra={}){const event={key:'',prevented:false,preventDefault(){this.prevented=true},target:this,...extra};for(const fn of this.listeners[type]||[])fn(event);return event}
  focus(){this.focused=true}
  querySelector(sel){return this.selectors?.[sel]??null}
  querySelectorAll(sel){return this.collections?.[sel]??[]}
}
const theme=new Element(),navToggle=new Element(),nav=new Element(),filters=new Element(),search=new Element(),count=new Element(),empty=new Element(),reset=new Element();
const categories=['all','Campaign','Digital','Identity'].map(category=>new Element({category}));
const cards=[['Identity','Morrow Editions'],['Digital','Vela Fieldwork'],['Campaign','Common Hour'],['Identity','Loom House']].map(([projectCategory,search])=>new Element({projectCategory,search}));
filters.collections={'[data-category]':categories};filters.hidden=true;empty.hidden=true;
const process=new Element(),tabs=['field','rules','edition'].map(stageTab=>new Element({stageTab})),panels=tabs.map(()=>new Element());
const previous=new Element(),next=new Element(),stageStatus=new Element(),controls=new Element(),navigation=new Element();
process.collections={'[data-stage-tab]':tabs,'[data-stage-panel]':panels};
process.selectors={'[data-stage-prev]':previous,'[data-stage-next]':next,'[data-stage-status]':stageStatus,'[data-stage-controls]':controls,'[data-stage-navigation]':navigation};
const form=new Element(),preview=new Element(),result=new Element(),clear=new Element(),fields=Object.fromEntries(['project','discipline','timeline','details'].map(name=>[name,new Element()]));
fields.discipline.value='Identity';form.elements={namedItem:n=>fields[n]};form.reportValidity=()=>true;form.reset=()=>{for(const e of Object.values(fields))e.value='';fields.discipline.value='Identity'};
const doc=new Element();doc.documentElement=new Element();doc.documentElement.classList={add(){}};
doc.selectors={'[data-theme-toggle]':theme,'[data-nav-toggle]':navToggle,'[data-nav-links]':nav,'[data-work-controls]':filters,'#work-search':search,'#work-count':count,'#work-empty':empty,'[data-clear-work]':reset,'[data-process]':process,'[data-brief-form]':form,'#brief-preview':preview,'#brief-result':result,'[data-clear-brief]':clear};
doc.collections={'[data-project]':cards};
const storage=new Map(),location={href:'https://example.invalid/work/?stage=rules'};
const context={document:doc,location,URL,history:{replaceState(a,b,url){location.href=String(url)}},localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},matchMedia:()=>({addEventListener(){}})};
vm.runInNewContext(source,context,{timeout:1000});
assert.equal(theme.hidden,false);
assert.equal(doc.documentElement.dataset.theme,'light');theme.dispatch('click');assert.equal(doc.documentElement.dataset.theme,'dark');assert.equal(storage.get('margin-press-theme'),'dark');theme.dispatch('click');assert.equal(doc.documentElement.dataset.theme,'light');
assert.equal(nav.dataset.open,'false');navToggle.dispatch('click');assert.equal(navToggle.getAttribute('aria-expanded'),'true');doc.dispatch('keydown',{key:'Escape'});assert.equal(nav.dataset.open,'false');assert.equal(navToggle.focused,true);
assert.equal(count.textContent,'4 of 4 projects');categories[2].dispatch('click');assert.equal(count.textContent,'1 of 4 projects');assert.deepEqual(cards.map(e=>e.hidden),[true,false,true,true]);
search.value='morrow';search.dispatch('input');assert.equal(count.textContent,'0 of 4 projects');assert.equal(empty.hidden,false);assert.match(location.href,/category=Digital/);assert.match(location.href,/q=morrow/);reset.dispatch('click');assert.equal(count.textContent,'4 of 4 projects');assert.equal(empty.hidden,true);assert.equal(search.focused,true);
assert.deepEqual(tabs.map(t=>t.getAttribute('aria-selected')),['false','true','false']);assert.deepEqual(panels.map(p=>p.hidden),[true,false,true]);
assert.equal(tabs[1].dispatch('keydown',{key:'End'}).prevented,true);assert.equal(next.disabled,true);assert.equal(tabs[2].focused,true);
tabs[2].dispatch('keydown',{key:'Home'});assert.equal(previous.disabled,true);assert.equal(stageStatus.textContent,'Stage 1 of 3');next.dispatch('click');assert.equal(stageStatus.textContent,'Stage 2 of 3');previous.dispatch('click');assert.equal(stageStatus.textContent,'Stage 1 of 3');
fields.project.value='   ';fields.details.value='Context';assert.equal(form.dispatch('submit').prevented,true);assert.match(result.textContent,/Add a project name/);
fields.project.value='<b>Sample</b>';fields.details.value='A synthetic note';assert.equal(form.dispatch('submit').prevented,true);assert.match(preview.textContent,/<b>Sample<\/b>/);assert.match(result.textContent,/nothing was sent or stored/i);
fields.details.value='Changed context';form.dispatch('input');assert.match(preview.textContent,/appears here/);clear.dispatch('click');assert.equal(fields.project.value,'');assert.equal(fields.project.focused,true);assert.equal(storage.size,1);
console.log('PASS actual app.js synthetic DOM contract: theme, nav, intersecting category/search and reset, stage deep link/keyboard/endpoint state, local brief validation/preview/invalidation/reset. Browser/visual execution not claimed.');
