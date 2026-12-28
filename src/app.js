/* Progressive enhancement: no requests, no storage except explicit local theme. */
document.documentElement.classList.add('js');
const q=(s,r=document)=>r.querySelector(s), qa=(s,r=document)=>[...r.querySelectorAll(s)];
const theme=q('[data-theme-toggle]');
if(theme)theme.hidden=false;
function preferredTheme(){try{return localStorage.getItem('margin-press-theme')||'light'}catch{return 'light'}}
function setTheme(value,remember=false){
  const selected=value==='dark'?'dark':'light';
  document.documentElement.dataset.theme=selected;
  q('meta[name="theme-color"]')?.setAttribute('content',selected==='dark'?'#20242d':'#f5f1e8');
  theme?.setAttribute('aria-pressed',String(selected==='dark'));
  theme?.setAttribute('aria-label',selected==='dark'?'Switch to light theme':'Switch to dark theme');
  if(remember)try{localStorage.setItem('margin-press-theme',selected)}catch{}
}
setTheme(preferredTheme());
theme?.addEventListener('click',()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark',true));
const navToggle=q('[data-nav-toggle]'),nav=q('[data-nav-links]');
if(navToggle)navToggle.hidden=false;
function setNav(open){if(!nav||!navToggle)return;nav.dataset.open=String(open);navToggle.setAttribute('aria-expanded',String(open));navToggle.setAttribute('aria-label',open?'Close navigation':'Open navigation')}
setNav(false);
navToggle?.addEventListener('click',()=>setNav(nav.dataset.open!=='true'));
nav?.addEventListener('click',event=>{if(event.target.closest('a'))setNav(false)});
document.addEventListener('keydown',event=>{if(event.key==='Escape'&&nav?.dataset.open==='true'){setNav(false);navToggle?.focus()}});
const media=matchMedia('(max-width: 675px)');media.addEventListener?.('change',()=>setNav(false));

const filters=q('[data-work-controls]');
if(filters){
  filters.hidden=false;
  const search=q('#work-search'),cards=qa('[data-project]'),categoryButtons=qa('[data-category]',filters),count=q('#work-count'),empty=q('#work-empty');
  let category='all';
  const url=new URL(location.href);const valid=categoryButtons.map(b=>b.dataset.category);
  if(valid.includes(url.searchParams.get('category')))category=url.searchParams.get('category');
  if(url.searchParams.has('q'))search.value=url.searchParams.get('q').slice(0,150);
  function apply(updateURL=true){
    const query=search.value.trim().toLocaleLowerCase();
    let visible=0;
    for(const card of cards){
      const match=(category==='all'||card.dataset.projectCategory===category)&&card.dataset.search.toLocaleLowerCase().includes(query);
      card.hidden=!match;if(match)visible++;
    }
    for(const b of categoryButtons)b.setAttribute('aria-pressed',String(b.dataset.category===category));
    count.textContent=visible+' of '+cards.length+' projects';
    empty.hidden=visible!==0;
    if(updateURL){const next=new URL(location.href);category==='all'?next.searchParams.delete('category'):next.searchParams.set('category',category);query?next.searchParams.set('q',search.value):next.searchParams.delete('q');history.replaceState(null,'',next)}
  }
  function reset(){category='all';search.value='';apply();search.focus()}
  categoryButtons.forEach(b=>b.addEventListener('click',()=>{category=b.dataset.category;apply()}));
  search.addEventListener('input',()=>apply());
  q('[data-clear-work]')?.addEventListener('click',reset);
  apply(false);
}

const process=q('[data-process]');
if(process){
  const tabs=qa('[data-stage-tab]',process),panels=qa('[data-stage-panel]',process),prev=q('[data-stage-prev]',process),next=q('[data-stage-next]',process),status=q('[data-stage-status]',process),controls=q('[data-stage-controls]',process),navigation=q('[data-stage-navigation]',process);
  controls.hidden=false;navigation.hidden=false;
  const url=new URL(location.href),requested=url.searchParams.get('stage');
  let active=Math.max(0,tabs.findIndex(t=>t.dataset.stageTab===requested));
  function choose(index,{focus=false,updateURL=true}={}){
    active=Math.max(0,Math.min(tabs.length-1,index));
    tabs.forEach((tab,i)=>{tab.setAttribute('aria-selected',String(i===active));tab.tabIndex=i===active?0:-1;panels[i].hidden=i!==active});
    prev.disabled=active===0;next.disabled=active===tabs.length-1;
    status.textContent='Stage '+(active+1)+' of '+tabs.length;
    if(updateURL){const u=new URL(location.href);u.searchParams.set('stage',tabs[active].dataset.stageTab);history.replaceState(null,'',u)}
    if(focus)tabs[active].focus();
  }
  tabs.forEach((tab,i)=>{
    tab.addEventListener('click',()=>choose(i));
    tab.addEventListener('keydown',event=>{
      let target;
      if(event.key==='ArrowRight')target=(i+1)%tabs.length;
      if(event.key==='ArrowLeft')target=(i-1+tabs.length)%tabs.length;
      if(event.key==='Home')target=0;
      if(event.key==='End')target=tabs.length-1;
      if(target!==undefined){event.preventDefault();choose(target,{focus:true})}
    });
  });
  prev.addEventListener('click',()=>choose(active-1));next.addEventListener('click',()=>choose(active+1));
  choose(active,{updateURL:false});
}

const brief=q('[data-brief-form]');
if(brief){
  brief.hidden=false;
  const preview=q('#brief-preview'),result=q('#brief-result'),clear=q('[data-clear-brief]');
  const names=['project','discipline','timeline','details'];
  function invalidate(){preview.textContent='Your local case outline appears here after preview.';result.textContent='Nothing has been sent. Preview again after editing.'}
  brief.addEventListener('input',invalidate);
  brief.addEventListener('submit',event=>{
    event.preventDefault();
    if(!brief.reportValidity())return;
    const values=Object.fromEntries(names.map(name=>[name,brief.elements.namedItem(name).value.trim()]));
    if(!values.project||!values.details){result.textContent='Add a project name and a brief description.';return}
    preview.textContent=['CASE STUDY OUTLINE — LOCAL PREVIEW','Project: '+values.project,'Discipline: '+values.discipline,'Timeline: '+(values.timeline||'Not specified'),'','Context:',values.details].join('\n');
    result.textContent='Local preview ready. You can select the text and copy it manually; nothing was sent or stored.';
  });
  clear?.addEventListener('click',()=>{brief.reset();invalidate();brief.elements.namedItem('project').focus()});
}
