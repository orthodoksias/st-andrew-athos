#!/usr/bin/env python3
"""Validate content fragments: balanced tags, id prefix, forbidden links/names. Usage: check_fragment.py FILE..."""
import sys, re, os
from html.parser import HTMLParser
VOID = {'br','hr','img','meta','link','input'}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.st=[]; s.ids=[]; s.err=[]
    def handle_starttag(s,t,a):
        d=dict(a)
        if 'id' in d: s.ids.append(d['id'])
        if t not in VOID: s.st.append(t)
    def handle_endtag(s,t):
        if t in VOID: return
        if not s.st or s.st[-1]!=t: s.err.append(f'unexpected </{t}> (open: {s.st[-3:]}) at line {s.getpos()[0]}'); 
        else: s.st.pop()
bad=0
for f in sys.argv[1:]:
    lang=f.split('/content/')[1].split('/')[0] if '/content/' in f else None
    t=open(f,encoding='utf8').read(); p=P(); p.feed(t); e=list(p.err)
    if p.st: e.append(f'unclosed: {p.st}')
    for i in p.ids:
        if lang and not i.startswith(lang+'-'): e.append(f'id {i} lacks prefix {lang}-')
    if len(set(p.ids))!=len(p.ids): e.append('duplicate ids in file')
    for pat,why in [(r'Талал|Talalay|Ταλαλά|Talalai','Talalay'),(r'youtu','YouTube'),(r'seraiskiti|hospitality\.vatopedi','')]:
        if why and re.search(pat,t,re.I): e.append('forbidden: '+why)
    if lang=='ru':
        for pat,why in [(r'wikipedia\.org|wikimedia\.org','Wikipedia link'),(r'meduza|carnegie','undesirable org'),(r'<img','img')]:
            if re.search(pat,t,re.I): e.append('forbidden in ru: '+why)
    if re.search(r'<img|<script|<style',t): e.append('img/script/style not allowed')
    if re.search(r'<h2',t): e.append('h2 not allowed in fragments (rubric title is set elsewhere)')
    print(('FAIL ' if e else 'ok   ')+f); 
    for x in e: print('   ',x); bad=1
sys.exit(bad)
