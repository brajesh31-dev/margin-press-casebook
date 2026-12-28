#!/usr/bin/env python3
"""Dependency-free static generation from editable content.json."""
import argparse
import html
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlparse, urljoin

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
E=lambda v:html.escape(str(v),quote=True)
ARROW='<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 12h13m-6-6 6 6-6 6" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
DIAG='<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M6 18 18 6M8 6h10v10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
BACK='<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M19 12H6m6 6-6-6 6-6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
SEARCH='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6"/><path d="m15 15 5 5"/></svg>'
SUN='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/></svg>'
MENU='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
SAFE=re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

def validate(data):
    base=urlparse(data['base_url'])
    if base.scheme!='https' or not base.netloc or not base.path.endswith('/') or base.query or base.fragment:
        raise ValueError('base_url must be the intended HTTPS deployment URL with trailing slash')
    if not data.get("edition_name") or not data.get("brand"):raise ValueError("Brand and edition name are required")
    if not data['projects'] or not data['notes']:raise ValueError('At least one project and note are required')
    slugs=set()
    for p in data['projects']:
        if not SAFE.fullmatch(p['slug']) or p['slug'] in slugs:raise ValueError('Invalid or duplicate project slug')
        slugs.add(p['slug'])
        if not (2<=len(p['stages'])<=6):raise ValueError('Use 2–6 process stages per project')
        stage_keys=set()
        for s in p['stages']:
            if not SAFE.fullmatch(s['key']) or s['key'] in stage_keys:raise ValueError('Duplicate or invalid stage')
            stage_keys.add(s['key'])
            if not (SRC/'assets'/f"{p['slug']}-{s['key']}.svg").is_file():raise ValueError('Missing project illustration')
        for k in ('title','number','category','discipline','year','description','brief','approach','outcome','credits'):
            if not isinstance(p[k],str) or not p[k].strip():raise ValueError('Empty project field '+k)
    note_slugs=set()
    for n in data['notes']:
        if not SAFE.fullmatch(n['slug']) or n['slug'] in note_slugs:raise ValueError('Invalid note slug')
        note_slugs.add(n['slug'])

class Site:
    def __init__(self,data,out):
        self.d=data;self.out=out;self.paths=[]
    def writing(self,path,title,description,heading,current,*,image=None,not_found=False):
        # All normal routes are relative, so they work in project subpaths and
        # offline static hosts. 404 is special: GitHub may serve it at arbitrary
        # unknown URL depth, so explicitly use the deployment base path.
        depth=len(Path(path).parts)-1
        pre='../'*depth
        if not_found:pre=urlparse(self.d['base_url']).path
        brand=E(self.d['brand']);edition=E(self.d['edition_name'])
        href=lambda target:E(pre+target)
        links=[('Casebook','work/','work'),('About','studio/','studio'),('Notes','notes/','notes'),('Outline','contact/','contact')]
        nav=''.join(f'<a href="{href(url)}"'+(' aria-current="page"' if current==key else '')+f'>{E(label)}</a>' for label,url,key in links)
        canonical=urljoin(self.d['base_url'], path.removesuffix('index.html'))
        if not_found:canonical=''
        social=urljoin(self.d['base_url'],image or 'assets/morrow-editions-edition.svg')
        meta=f'<link rel="canonical" href="{E(canonical)}">' if canonical else '<meta name="robots" content="noindex">'
        jsonld=''
        if canonical:
            schema={'@context':'https://schema.org','@type':'WebPage','name':title,'description':description,'url':canonical,'isPartOf':{'@type':'WebSite','name':self.d['edition_name'],'url':self.d['base_url']}}
            jsonld=f'<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace("<",chr(92)+"u003c")}</script>'
        return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>{E(title)} | {edition}</title><meta name="description" content="{E(description)}">{meta}
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)} | {edition}"><meta property="og:description" content="{E(description)}"><meta property="og:image" content="{E(social)}">
{f'<meta property="og:url" content="{E(canonical)}">' if canonical else ''}
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#f5f1e8">
<link rel="icon" href="{href('assets/favicon.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{href('assets/styles.css')}">
{jsonld}<script src="{href('assets/app.js')}" defer></script></head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap nav"><a href="{href('index.html')}" class="brand" aria-label="{brand} home">{brand}<span class="brand-mark">.</span></a>
<nav class="nav-links" data-nav-links id="site-navigation" aria-label="Main navigation">{nav}</nav>
<button type="button" class="theme-toggle" data-theme-toggle aria-label="Switch to dark theme" aria-pressed="false" hidden>{SUN}</button>
<button type="button" class="nav-toggle" data-nav-toggle aria-label="Open navigation" aria-controls="site-navigation" aria-expanded="false" hidden>{MENU}</button></div></header>
<main id="main" tabindex="-1">{heading}</main>
<footer class="site-footer"><div class="wrap"><div class="footer-top"><div><p class="eyebrow">The next case</p><h2>Give the work<br>a story.</h2></div><a class="action" href="{href('contact/')}">Outline a case {ARROW}</a></div>
<div class="footer-bottom"><a class="brand" href="{href('index.html')}">{brand}<span class="brand-mark">.</span></a><p>© {E(self.d['copyright_year'])} Fictional process journal.<br>Original reusable editorial casebook.</p><div class="footer-links"><a href="{href('work/')}">Work</a><a href="{href('studio/')}">Studio</a><a href="{href('privacy/')}">Privacy</a></div></div></div></footer></body></html>'''
    def put(self,path,title,description,body,current='',**kw):
        file=self.out/path;file.parent.mkdir(parents=True,exist_ok=True)
        file.write_text(self.writing(path,title,description,body,current,**kw),encoding='utf-8')
        if not kw.get('not_found'):self.paths.append(path)
    def img(self,p,stage,pre='',lazy=True,decorative=False):
        file=f'{p["slug"]}-{stage["key"]}.svg'
        alt='' if decorative else f'Original concept artwork for {p["title"]}: {stage["title"]}'
        return f'<img src="{E(pre+"assets/"+file)}" alt="{E(alt)}" width="1200" height="900" decoding="async"{" loading=lazy" if lazy else ""}>'
    def card(self,p,pre=''):
        search=' '.join([p['title'],p['category'],p['discipline'],p['description'],p['year']])
        return f'''<article class="project-card" data-project data-project-category="{E(p['category'])}" data-search="{E(search)}"><a href="{E(pre+"work/"+p['slug']+"/")}" aria-label="View {E(p['title'])} case study"><div class="card-image">{self.img(p,p['stages'][-1],pre)}</div><div class="card-metadata"><span class="micro">{E(p['number'])} / {E(p['category'])}</span><span class="micro">{E(p['year'])}</span></div><div class="card-title"><h3>{E(p['title'])}</h3>{DIAG}</div><p>{E(p['description'])}</p></a></article>'''
    def grid(self,pre='',filter=False):
        controls=''
        if filter:
            cats=['all']+sorted({p['category'] for p in self.d['projects']})
            buttons=''.join(f'<button type="button" data-category="{E(x)}" aria-pressed="{str(x=="all").lower()}">{E("All work" if x=="all" else x)}</button>' for x in cats)
            controls=f'''<div class="project-controls" data-work-controls hidden><div class="filter-bar" aria-label="Project categories">{buttons}</div><label class="search-box">{SEARCH}<span class="sr-only">Search projects</span><input type="search" id="work-search" placeholder="Find a project" maxlength="150" autocomplete="off"></label><p class="count" id="work-count" role="status" aria-live="polite"></p></div>'''
        cards=''.join(self.card(p,pre) for p in self.d['projects'])
        empty='<div id="work-empty" class="empty-state" hidden><h3>Nothing in this selection.</h3><p>Try another category or a shorter search.</p><button type="button" class="action secondary" data-clear-work>Clear filters</button></div>' if filter else ''
        return controls+f'<div class="project-grid">{cards}</div>'+empty
    def note_list(self,pre=''):
        return '<ul class="notes-list">'+''.join(f'<li><a class="note-row" href="{E(pre+"notes/"+n["slug"]+"/")}"><span class="micro">{E(n["category"])} / {E(n["date"][:4])}</span><div><h3>{E(n["title"])}</h3><p>{E(n["summary"])}</p></div>{DIAG}</a></li>' for n in self.d['notes'])+'</ul>'
    def home(self):
        p=self.d['projects'][0]
        body=f'''<div class="wrap hero"><div class="hero-copy"><p class="eyebrow">Casebook / Issue 01 — Process journal</p><h1>Work in the <em>margins.</em></h1><p class="lead">{E(self.d['tagline'])}</p><a class="action" href="work/">Read the casebook {ARROW}</a><div class="hero-bottombar"><span class="micro">Four complete cases / 12 studies</span><span class="micro">Design / 2025–26</span></div></div>
<figure class="hero-art"><a href="work/{E(p['slug'])}/" aria-label="Explore the featured project {E(p['title'])}"><div class="crop">{self.img(p,p['stages'][-1],lazy=False)}<span class="badge micro">Case / {E(p['number'])}</span></div></a><figcaption class="hero-note"><span><strong>{E(p['title'])}</strong><br><span class="micro">{E(p['discipline'])}</span></span><span class="micro">{E(p['year'])}</span></figcaption></figure></div>
<section class="section rule"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">01 / Casebook index</p><h2>Four case stories.</h2></div><p>A process journal, not just a project grid. Open a complete case to read the question, visual decisions, final concept and credits.</p></div>{self.grid()}</div></section>
<section class="section studio-band"><div class="wrap studio-band-inner"><div><p class="eyebrow">02 / Reading the work</p><h2>The work has a history.</h2><p class="lead">The format is simple: a question, a set of deliberate decisions, and a useful outcome. Replace the fictional projects with your own evidence.</p><a class="action secondary" href="studio/">About the casebook {ARROW}</a></div><ol class="principles"><li><span class="micro">01</span><div><strong>Start with the question.</strong><p>Give the reader a clear reason to care about the work.</p></div></li><li><span class="micro">02</span><div><strong>Make the decisions visible.</strong><p>Show how a visual idea becomes a system.</p></div></li><li><span class="micro">03</span><div><strong>Be honest about outcomes.</strong><p>Use real results, or describe the work without invented metrics.</p></div></li></ol></div></section>
<section class="section"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">03 / Notebook</p><h2>Margin notes.</h2></div><p>Short observations on making, editing and documenting a design practice.</p></div>{self.note_list()}</div></section>'''
        self.put('index.html','Work in the margins',self.d['intro'],body)
    def work(self):
        self.put('work/index.html','Casebook index','Explore four fictional projects and their complete process case stories.',f'''<div class="wrap page-heading"><p class="eyebrow">Journal / Casebook index</p><h1>The casebook.</h1><p class="lead">Browse the fictional design studies by discipline or title. Each case includes a complete narrative and selectable process illustrations.</p></div><section class="section"><div class="wrap">{self.grid('../',True)}</div></section>''','work')
    def case(self,p,i):
        pre='../../'; stages=p['stages']; tabs='';panels=''
        for j,s in enumerate(stages):
            key=E(s['key']);tabs+=f'<button type="button" class="stage-tab" role="tab" id="tab-{key}" data-stage-tab="{key}" aria-controls="stage-{key}" aria-selected="{str(j==0).lower()}" tabindex="{0 if j==0 else -1}">{self.img(p,s,pre,decorative=True)}<span class="stage-label"><span class="micro">{j+1:02}</span>{E(s["title"])}</span></button>'
            panels+=f'<article class="stage-panel" id="stage-{key}" role="tabpanel" aria-labelledby="tab-{key}" data-stage-panel="{key}" tabindex="0"><figure>{self.img(p,s,pre)}<figcaption class="micro">Original concept image / {j+1:02}</figcaption></figure><div><p class="eyebrow">{E(s["subtitle"])}</p><h3>{E(s["title"])}</h3><p>{E(s["note"])}</p></div></article>'
        nextp=self.d['projects'][(i+1)%len(self.d['projects'])]
        cover=self.img(p,stages[-1],pre,lazy=False)
        body=f'''<div class="wrap"><a class="crumb" href="../">{BACK} All projects</a><header class="case-header"><div><p class="eyebrow">Case study / {E(p['number'])}</p><h1>{E(p['title'])}</h1></div><div><p class="lead">{E(p['description'])}</p><div class="case-meta"><dl><dt>Discipline</dt><dd>{E(p['discipline'])}</dd></dl><dl><dt>Year</dt><dd>{E(p['year'])}</dd></dl></div></div></header>
<figure class="case-cover">{cover}<figcaption class="micro">{E(p['title'])} / Original fictional design concept</figcaption></figure></div>
<section class="section"><div class="wrap"><div class="case-body"><h2>The brief.</h2><p>{E(p['brief'])}</p></div><div class="case-body"><h2>The approach.</h2><p>{E(p['approach'])}</p></div></div></section>
<section class="section process" data-process><div class="wrap"><div class="section-heading"><div><p class="eyebrow">Process / {len(stages)} studies</p><h2>Behind the work.</h2></div><p>Explore the stages using the filmstrip, previous and next controls, or the left and right arrow keys when a stage is focused.</p></div><div class="stage-controls" style="--stages:{len(stages)}" data-stage-controls role="tablist" aria-label="Design stages" hidden>{tabs}</div>{panels}<div class="stage-nav" data-stage-navigation hidden><button type="button" data-stage-prev>← Previous</button><output data-stage-status aria-live="polite">Stage 1 of {len(stages)}</output><button type="button" data-stage-next>Next →</button></div></div></section>
<section class="section"><div class="wrap"><div class="case-body"><h2>The outcome.</h2><p>{E(p['outcome'])}</p></div><div class="case-body"><h2>Credits.</h2><p>{E(p['credits'])}</p></div><div class="related"><span class="micro">Next project / {E(nextp['number'])}</span><a href="../{E(nextp['slug'])}/">{E(nextp['title'])} {DIAG}</a></div></div></section>'''
        self.put(f"work/{p['slug']}/index.html",p['title'],p['description'],body,'work',image=f"assets/{p['slug']}-{stages[-1]['key']}.svg")
    def studio(self):
        services=[('Identity','Visual languages, publication systems and art direction that feel coherent at small and large scales.'),('Digital','Considered interface concepts with clear information hierarchy, practical states and readable layouts.'),('Campaign','Graphic systems that connect notices, programmes and supporting editorial material.')]
        cards=''.join(f'<article class="service"><span class="eyebrow">0{i+1}</span><h3>{E(title)}</h3><p>{E(copy)}</p></article>' for i,(title,copy) in enumerate(services))
        self.put('studio/index.html','About the casebook','Read the editorial approach behind the fictional Margin Press Casebook.',f'''<div class="wrap page-heading"><p class="eyebrow">About / Editorial colophon</p><h1>The colophon.</h1><p class="lead">A deliberately small, fictional editorial journal centred on the craft of visual systems and documented process.</p></div><section class="section"><div class="wrap studio-layout"><div class="studio-graphic" aria-label="Original Margin Press typographic mark"><span class="eyebrow">MP / Casebook mark</span><div class="graphic-mark" aria-hidden="true">M<i>P</i>.</div><div class="label-line"><span class="micro">Editorial casebook</span><span class="micro">Concept / 2026</span></div></div><div class="prose"><h2>Room to breathe.</h2><p>{E(self.d['intro'])}</p><p>We are interested in the point where visual design becomes a useful system: a cover that can accommodate a new title, an interface with a clear information hierarchy, or a programme card that still makes sense when the page is small.</p><p>The fictional casebook demonstrates a way to organise a body of work. It is not accepting project bookings or representing actual clients. Personalise the name, case stories and author details before using this as a real portfolio.</p><a class="action" href="../work/">Read the casebook {ARROW}</a></div></div></section>
<section class="section rule"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">Editorial lenses / Example</p><h2>Ways to read.</h2></div><p>Three broad disciplines that illustrate how to organise a portfolio’s case stories.</p></div><div class="service-grid">{cards}</div></div></section>''','studio')
    def notes(self):
        self.put('notes/index.html','Margin notes','Short original notes on documenting and designing useful visual systems.',f'''<div class="wrap page-heading"><p class="eyebrow">Notebook / Original writing</p><h1>Margin notes.</h1><p class="lead">A small library of observations on process, readability and presenting design work.</p></div><section class="section"><div class="wrap">{self.note_list('../')}</div></section>''','notes')
        for n in self.d['notes']:
            paragraphs=''.join(f'<p>{E(t)}</p>' for t in n['paragraphs'])
            self.put('notes/'+n['slug']+'/index.html',n['title'],n['summary'],f'''<div class="wrap"><a class="crumb" href="../">{BACK} All notes</a><header class="page-heading article-heading"><p class="eyebrow">{E(n['category'])} / Note</p><h1>{E(n['title'])}</h1><span class="micro">{E(n['date'])} / Margin Press demo editor</span><p class="lead">{E(n['summary'])}</p></header></div><section class="section"><article class="wrap prose">{paragraphs}<p><a href="../">Return to the notebook.</a></p></article></section>''','notes')
    def contact(self):
        self.put('contact/index.html','Outline a case','Prepare a local fictional case-study outline without sending or storing information.',f'''<div class="wrap page-heading"><p class="eyebrow">Outline / Local demonstration</p><h1>Outline your next case.</h1><p class="lead">A small, practical tool for outlining a case study before writing it. This demo does not send messages, create bookings or store entered details.</p></div><section class="section"><div class="wrap contact-layout"><div class="contact-copy"><p class="eyebrow">Before you begin</p><h2 style="font-family:var(--serif);font-size:2.4rem;line-height:1.04;font-weight:400;letter-spacing:-.04em">A useful outline can be short.</h2><p>Give the case a label, choose the discipline, and describe the question that shaped the work. Use fictional sample information only in this public demo.</p><p>The preview stays in the page and disappears on reload. It is not emailed, downloaded or saved automatically. You can select the preview text manually if you choose.</p><p><a href="../privacy/" style="text-decoration:underline">Read the privacy notes.</a></p><noscript><p>JavaScript is needed to generate a local brief preview. No form is sent when JavaScript is unavailable.</p></noscript></div>
<form class="contact-form" data-brief-form hidden><div class="field"><label for="brief-project">Project name <span>(required)</span></label><input id="brief-project" name="project" required maxlength="80" autocomplete="off" placeholder="Example: a publication identity"></div><div class="field-row"><div class="field"><label for="brief-discipline">Discipline</label><select id="brief-discipline" name="discipline"><option>Identity</option><option>Digital</option><option>Campaign</option><option>Other</option></select></div><div class="field"><label for="brief-timeline">Timeline <span>(optional)</span></label><input id="brief-timeline" name="timeline" maxlength="80" autocomplete="off" placeholder="Example: flexible"></div></div><div class="field"><label for="brief-details">Context <span>(required)</span></label><textarea id="brief-details" name="details" required maxlength="700" placeholder="What is the question this project should answer?"></textarea></div><div class="form-actions"><button type="submit" class="action">Preview locally {ARROW}</button><button type="button" class="action secondary" data-clear-brief>Clear</button></div><p class="brief-result" id="brief-result" role="status" aria-live="polite">Nothing has been sent.</p><div class="brief-preview" id="brief-preview" tabindex="0" aria-label="Local case outline preview">Your local case outline appears here after preview.</div></form></div></section>''','contact')
    def privacy(self):
        self.put('privacy/index.html','Privacy','Privacy and fictional demonstration boundaries for this local-first static template.',f'''<div class="wrap page-heading"><p class="eyebrow">Colophon / Privacy</p><h1>Privacy.</h1><p class="lead">The template keeps its public demo deliberately simple.</p></div><section class="section"><article class="wrap prose"><h2>No submissions</h2><p>The brief builder runs entirely in your browser. It does not send, save or download the entered text. Refresh or clear the form to remove the preview. Do not enter personal or confidential information in a public demonstration.</p><h2>Theme preference</h2><p>Choosing light or dark mode stores one preference, <code>margin-press-theme</code>, in local browser storage when available. No project, query or brief data is stored by the website. Search and stage changes may appear in the current page URL.</p><h2>Hosting</h2><p>This static project does not include external analytics, third-party fonts, advertising, tracking pixels or a contact service. The hosting provider may have its own request logging and service policies; review those before deploying a real site.</p><h2>Fictional material</h2><p>All sample clients, projects, graphic assets and dates are illustrations authored for this template. They are not real client work or invitations to real events. Replace them with an accurate portfolio before launching a personal or commercial site.</p><h2>Customisation</h2><p>If you add analytics, a contact service, embeds or other network features, revise this notice and implement suitable data handling. This page describes the demo, not an assessment of any future deployment.</p></article></section>''')
    def error(self):
        self.put('404.html','Page not found','This page could not be found.',f'''<div class="wrap error-page"><div><p class="eyebrow">Error / 404</p><h1>Off the page.</h1><p>The page you were looking for is not part of this edition. Return to the project index or start from the homepage.</p><a class="action" href="{E(urlparse(self.d['base_url']).path)}">Return home {ARROW}</a></div></div>''',not_found=True)
    def build(self):
        self.out.mkdir(parents=True,exist_ok=True);(self.out/'assets').mkdir(exist_ok=True)
        for f in (SRC/'assets').glob('*.svg'):shutil.copyfile(f,self.out/'assets'/f.name)
        shutil.copyfile(SRC/'styles.css',self.out/'assets/styles.css');shutil.copyfile(SRC/'app.js',self.out/'assets/app.js')
        self.home();self.work()
        for i,p in enumerate(self.d['projects']):self.case(p,i)
        self.studio();self.notes();self.contact();self.privacy();self.error()
        locs=''.join(f'<url><loc>{E(urljoin(self.d["base_url"],p.removesuffix("index.html")))}</loc></url>' for p in self.paths)
        (self.out/'sitemap.xml').write_text('<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+locs+'</urlset>\n',encoding='utf-8')
        (self.out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+self.d['base_url']+'sitemap.xml\n',encoding='utf-8')
        (self.out/'.nojekyll').write_text('',encoding='utf-8')
        print(f'Built {len(self.paths)} canonical routes + 404; {len(self.d["projects"])} case studies; {len(self.d["notes"])} notes.')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=ROOT/'site')
    ap.add_argument('--base-url')
    args=ap.parse_args();data=json.loads((SRC/'content.json').read_text())
    if args.base_url:data['base_url']=args.base_url
    validate(data);Site(data,args.output.resolve()).build()
if __name__=='__main__':main()
