"""Build and check the public Gravitas documentation without dependencies."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from template import e, render

ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'site'

def directory(projects):
    cards=''.join(f'''<a class="project-card" href="{e(d['url'])}"><p class="eyebrow">{e(d['category'])}</p><h3>{e(d['name'])}</h3><p>{e(d['description'])}</p><span>Explore {e(d['name'])}</span></a>''' for d in projects)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gravitas · Apps for your everyday</title><meta name="description" content="Explore Gravitas apps and services, their capabilities, protocols, releases and Bazaar listings."><meta name="theme-color" content="#101b24"><link rel="canonical" href="https://jeethsuresh.github.io/"><link rel="stylesheet" href="./gravitas.css"><link rel="icon" href="./favicon.svg" type="image/svg+xml">
<style>.directory-hero{{padding-block:6rem 4rem;max-width:860px;margin-left:0}}.directory-hero h1{{font-size:clamp(4rem,10vw,8rem)}}.project-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.5rem;margin:2.5rem 0 5rem}}.project-card{{display:flex;flex-direction:column;text-decoration:none;border:1px solid var(--line);border-radius:8px;padding:1.8rem;background:var(--surface)}}.project-card:hover{{border-color:var(--accent);color:var(--text)}}.project-card h3{{font-size:1.6rem}}.project-card>p:not(.eyebrow){{color:var(--muted);margin:1.2rem 0 2rem;flex:1}}.project-card>span{{color:var(--accent);font-size:.9375rem;font-weight:650}}.project-card .eyebrow{{font-size:.875rem;letter-spacing:.08em}}.directory-heading{{padding-top:2.5rem;border-top:1px solid var(--line)}}.directory-heading p{{color:var(--muted);margin-top:1rem}}@media(max-width:1000px){{.project-grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}@media(max-width:650px){{.project-grid{{grid-template-columns:1fr}}.directory-hero{{padding-block:3rem}}}}</style></head>
<body><a class="skip" href="#main">Skip to content</a><header class="site-header wrap"><a class="brand" href="https://gravitas.cool"><span class="brand-mark" aria-hidden="true"></span>GRAVITAS</a><nav aria-label="Page"><a href="#projects">The collection</a><a href="https://apps.gravitas.cool">Open Bazaar</a></nav></header>
<main id="main" class="wrap"><section class="directory-hero"><p class="eyebrow">The project collection</p><h1>Gravitas</h1><p class="headline">Apps for your everyday.</p><p class="lede">Plan a day, start a conversation, keep your work together or make time to play. Explore the current Gravitas apps and services, what each can do, and how they connect.</p></section><section id="projects" aria-labelledby="project-title"><div class="directory-heading"><h2 id="project-title">Find your next useful thing.</h2><p>Each project has its own capabilities, protocol details, release links and Bazaar connection.</p></div><div class="project-grid">{cards}</div></section></main>
<footer class="wrap"><div><a class="brand" href="https://gravitas.cool">GRAVITAS</a><p>Current apps and services · Reviewed November 29, 2026</p></div><nav aria-label="More"><a href="https://apps.gravitas.cool">Bazaar</a><a href="https://github.com/jeethsuresh/jeethsuresh.github.io">Website source</a></nav></footer></body></html>
'''

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set();self.urls=[];self.headings=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, 'Duplicate anchor'
            self.ids.add(attrs['id'])
        if tag=='h1':self.headings+=1
        for key in ['href','src']:
            if attrs.get(key):self.urls.append(attrs[key])

def check_page(path,content):
    parsed=Page();parsed.feed(content)
    assert parsed.headings==1, path
    for url in parsed.urls:
        parts=urlsplit(url)
        if parts.scheme:
            assert parts.scheme=='https' and parts.netloc, url
        elif parts.path:
            target=(path.parent/parts.path).resolve()
            assert target.is_relative_to(SITE) and target.is_file(), url
        elif parts.fragment:
            assert parts.fragment in parsed.ids, url

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    projects=json.loads((ROOT/'projects/collection.json').read_text())
    assert len({d['slug'] for d in projects})==len(projects)
    outputs={SITE/'index.html':directory(projects)}
    for slug in ['morsel','railyard']:
        d=json.loads((ROOT/'projects'/f'{slug}.json').read_text())
        assert d['canonical']==f'https://jeethsuresh.github.io/{slug}/'
        assert d.get('pcr','none')=='none'
        manifest=json.loads((SITE/slug/'integration.json').read_text())
        assert manifest['provided_protocols']==[] and manifest['consumed_protocols']==[]
        assert manifest['source_revision']==d['source_revision']
        outputs[SITE/slug/'index.html']=render(d)
    for target,content in outputs.items():
        check_page(target,content)
        if args.check:assert target.read_text()==content, 'Run python3 scripts/build.py'
        else:target.write_text(content)
    print(f'Validated directory, {len(projects)} project links and 2 project sites')

if __name__=='__main__':main()
