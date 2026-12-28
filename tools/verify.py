#!/usr/bin/env python3
"""Static verification of generated public routes, local links, metadata, a11y wiring and source boundaries."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote
from xml.etree import ElementTree
import argparse
import hashlib
import json
import re
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
def require(condition,message):
    if not condition:raise AssertionError(message)

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids=[];self.links=[];self.resources=[];self.tags=[];self.meta={};self.canonical=[];self.labels=[];self.aria_refs=[];self.images=[];self.title=0;self.h1=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);self.tags.append((tag,a))
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if tag in {'script','img','source','iframe','audio','video'} and 'src' in a:self.resources.append(a['src'])
        if tag=='link' and 'href' in a:
            if a.get('rel')=='canonical':self.canonical.append(a['href'])
            else:self.resources.append(a['href'])
        if tag=='meta':
            key=a.get('name') or a.get('property') or a.get('http-equiv')
            if key:self.meta[key]=a.get('content','')
        if tag=='label' and 'for' in a:self.labels.append(a['for'])
        for key in ['aria-controls','aria-labelledby','aria-describedby']:
            if key in a:self.aria_refs+=a[key].split()
        if tag=='img':self.images.append(a)
        if tag=='title':self.title+=1
        if tag=='h1':self.h1+=1

def hashes(directory):
    return {p.relative_to(directory).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.rglob('*') if p.is_file()}

SVG_NAMESPACE = 'http://www.w3.org/2000/svg'

def verify_svg_markup(raw, label):
    root=ElementTree.fromstring(raw)
    require(root.tag=='{'+SVG_NAMESPACE+'}svg','SVG root namespace invalid: '+label)
    # The only URL literal permitted is the exact standard SVG namespace.
    # Compare complete parsed URL components, not a partial host regex.
    for url in re.findall(r"""https?://[^\s"'<>]+""",raw,re.I):
        parsed=urlparse(url)
        require(url==SVG_NAMESPACE and parsed.scheme=='http' and parsed.hostname=='www.w3.org'
                and parsed.path=='/2000/svg' and parsed.netloc=='www.w3.org'
                and not parsed.query and not parsed.fragment,
                'Unexpected external SVG reference: '+label)
    for el in root.iter():
        tag=el.tag.rsplit('}',1)[-1].lower()
        require(tag not in {'image','script','foreignobject'},'Unexpected embedded SVG content: '+label)
        for attr,value in el.attrib.items():
            key=attr.rsplit('}',1)[-1].lower()
            # Only local fragment references such as url(#drop) are allowed.
            if key in {'href','src'}:
                require(re.fullmatch(r'#[A-Za-z_][A-Za-z0-9_.-]*',value),'Unexpected SVG href/src: '+label)
            require(not key.startswith('on'),'Unexpected SVG event handler: '+label)
            for reference in re.findall(r'url\(\s*([^)]*?)\s*\)',value,re.I):
                require(re.fullmatch(r'#[A-Za-z_][A-Za-z0-9_.-]*',reference),'Unexpected SVG paint reference: '+label)

def verify_svg_regressions():
    verify_svg_markup('<svg xmlns="'+SVG_NAMESPACE+'"><rect filter="url(#shadow)"/></svg>','standard namespace and local paint')
    bad_urls=[
        'http://wwwXw3Xorg/2000/svg',
        'http://www.w3.org.evil.invalid/2000/svg',
        'http://www.w3.org/2000/svg/extra',
        'http://www.w3.org/2000/svg?other=1',
        'http://www.w3.org@elsewhere.invalid/2000/svg',
        'https://www.w3.org/2000/svg',
    ]
    cases=['<svg xmlns="'+SVG_NAMESPACE+'"><g data-reference="'+url+'"/></svg>' for url in bad_urls]
    cases+=['<svg xmlns="'+SVG_NAMESPACE+'"><image href="#local"/></svg>',
            '<svg xmlns="'+SVG_NAMESPACE+'"><g style="fill:url(//example.invalid/paint)"/></svg>',
            '<svg xmlns="'+SVG_NAMESPACE+'"><g onclick="noop()"/></svg>']
    for case in cases:
        try:verify_svg_markup(case,'negative security regression')
        except AssertionError:continue
        raise AssertionError('Rejected SVG fixture unexpectedly passed')
    print(f'PASS {len(cases)} exact SVG namespace/reference security regressions.')

def verify(site):
    data=json.loads((ROOT/'src/content.json').read_text());base=urlparse(data['base_url'])
    pages=sorted(site.rglob('*.html'));expected=6+len(data['projects'])+len(data['notes'])+1
    require(len(pages)==expected,f'Expected {expected} pages incl 404; got {len(pages)}')
    canonicals=[];link_count=0;image_count=0;ids_count=0;stages_count=0;parsed={}
    for file in pages:
        page=Page();page.feed(file.read_text());path=file.relative_to(site).as_posix();parsed[path]=page
        require(page.title==1 and page.h1==1,f'Exactly one title/H1: {path}')
        require(len(set(page.ids))==len(page.ids),f'Duplicate IDs: {path}')
        ids_count+=len(page.ids)
        require('main' in page.ids and '#main' in page.links,'Missing skip target: '+path)
        require(set(page.labels+page.aria_refs)<=set(page.ids),'Missing label/ARIA target: '+path)
        require(page.meta.get('description') and page.meta.get('viewport'),'Missing metadata '+path)
        require("form-action 'none'" in page.meta['Content-Security-Policy'] and "connect-src 'none'" in page.meta['Content-Security-Policy'],'No-submit/no-connect CSP missing')
        if path=='404.html':
            require(page.meta.get('robots')=='noindex' and not page.canonical,'404 should not index')
        else:
            require(len(page.canonical)==1 and page.canonical[0].startswith(data['base_url']),'Canonical malformed '+path)
            canonicals+=page.canonical
        for href in page.links+page.resources:
            u=urlparse(href)
            require(not u.scheme and not u.netloc,'Unexpected external resource or link: '+href)
            fragment=unquote(u.fragment)
            if u.path.startswith(base.path):dest=site/unquote(u.path[len(base.path):])
            elif u.path:dest=file.parent/unquote(u.path)
            else:dest=file
            if dest.is_dir():dest=dest/'index.html'
            require(dest.resolve().is_relative_to(site.resolve()),f'Link escapes output: {href}')
            require(dest.is_file(),f'Broken local route/resource {path}: {href}')
            if fragment and dest.suffix=='.html':
                p=Page();p.feed(dest.read_text());require(fragment in p.ids,'Broken local anchor '+href)
            link_count+=1
        for a in page.images:
            require('alt' in a and a.get('width')=='1200' and a.get('height')=='900','Image missing alt/dimensions '+path)
            image_count+=1
        require(not any(tag in {'audio','video','iframe','embed','object'} for tag,_ in page.tags),'Unexpected media/external embed')
        require(not any(tag=='form' and ('action' in a or 'method' in a) for tag,a in page.tags),'Unexpected form action')
        stage_tabs=[a for tag,a in page.tags if tag=='button' and 'data-stage-tab' in a]
        stage_panels=[a for tag,a in page.tags if 'data-stage-panel' in a]
        if stage_tabs:
            require(len(stage_tabs)==len(stage_panels),'Stage tab/panel count mismatch')
            require(sum(a.get('aria-selected')=='true' for a in stage_tabs)==1,'Initial stage selection mismatch')
            require(all('hidden' not in a for a in stage_panels),'No-JS stage content hidden')
            stages_count+=len(stage_tabs)
    require(len(set(canonicals))==len(canonicals),'Duplicate canonical URLs')
    sitemap=ElementTree.parse(site/'sitemap.xml')
    actual=[node.text for node in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    require(set(actual)==set(canonicals) and len(actual)==len(canonicals),'Sitemap differs from canonical routes')
    require(data['base_url']+'sitemap.xml' in (site/'robots.txt').read_text(),'Robots sitemap mismatch')
    svgs=sorted((site/'assets').glob('*.svg'))
    verify_svg_regressions()
    for p in svgs:
        verify_svg_markup(p.read_text(),p.name)
    require(len(svgs)==1+sum(len(p['stages']) for p in data['projects']),'Unexpected vector art count')
    app=(site/'assets/app.js').read_text()
    require(not re.search(r'\b(fetch|XMLHttpRequest|sendBeacon|AudioContext|WebSocket|window\.open|eval)\s*\(',app),'Unapproved network/runtime behavior')
    require('event.preventDefault()' in app and 'preview.textContent' in app,'Local preview safety boundary missing')
    require('localStorage.setItem(\'margin-press-theme\'' in app and app.count('localStorage.setItem(')==1,'Unexpected storage write')
    subprocess.run(['node','--check',str(site/'assets/app.js')],check=True)
    print(f'PASS {len(pages)} HTML routes; {len(canonicals)} canonical sitemap URLs; {link_count} local links/resources; {ids_count} unique page IDs; {image_count} image references; {len(svgs)} original SVGs; {stages_count} stage tab/panel pairs; no external resource URLs.')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--site',type=Path,default=ROOT/'site');ap.add_argument('--deterministic',action='store_true')
    args=ap.parse_args();verify(args.site.resolve())
    if args.deterministic:
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/'a';b=Path(tmp)/'b'
            for out in (a,b):subprocess.run(['python3',str(ROOT/'tools/build.py'),'--output',str(out)],check=True)
            require(hashes(a)==hashes(b)==hashes(args.site),'Non-deterministic build or stale generated output')
            print('PASS two fresh deterministic builds match generated output byte-for-byte.')
if __name__=='__main__':main()
