#!/usr/bin/env python3
"""Assemble index.html from src/template.html, src/site.js and src/content/<lang>/<rubric>/*.html"""
import re, os, sys, glob
ROOT = os.path.dirname(os.path.abspath(__file__))
LANGS = ['ru', 'el', 'en']
RUB = ['history', 'abbots', 'persons', 'present', 'archive', 'photos', 'relics', 'contacts']
NAV = {
 'ru': ['История', 'Настоятели', 'Личности', 'Нынешняя жизнь', 'Архив', 'Фотографии', 'Святыни и обители', 'Контакты'],
 'el': ['Ιστορία', 'Δικαίοι', 'Πρόσωπα', 'Σήμερα', 'Αρχείο', 'Φωτογραφίες', 'Κειμήλια και μονές', 'Επικοινωνία'],
 'en': ['History', 'Abbots', 'People', 'Today', 'Archive', 'Photographs', 'Relics and houses', 'Contacts'],
}
LABEL = {'ru': 'Разделы', 'el': 'Ενότητες', 'en': 'Sections'}
ids = set(); errors = []

def strip(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()

def build_lang(lang):
    main, items = [], []
    for r, label in zip(RUB, NAV[lang]):
        d = f'{ROOT}/src/content/{lang}/{r}'
        files = sorted(glob.glob(d + '/*.html'))
        body = '\n'.join(open(f, encoding='utf8').read().strip() for f in files)
        for i in re.findall(r'\sid="([^"]+)"', body):
            if i in ids: errors.append(f'duplicate id {i}')
            ids.add(i)
        main.append(f'<section class="ch" id="sec-{lang}-{r}">\n{body}\n</section>')
        subs, stack = [], []
        for lvl, attrs, text in re.findall(r'<h([34])([^>]*)>(.*?)</h\1>', body, re.S):
            m = re.search(r'id="([^"]+)"', attrs)
            if not m: continue
            nv = re.search(r'data-nav="([^"]+)"', attrs)
            subs.append((int(lvl), m.group(1), nv.group(1) if nv else strip(text)))
        li = f'<li><a href="#{lang}-{r}">{label}</a>'
        if subs:
            li += '<ul>'; depth = 3; open_li = False
            for lvl, i, t in subs:
                if lvl == 3:
                    if open_li: li += '</li>' if depth == 3 else '</ul></li>'
                    li += f'<li><a href="#{i}">{t}</a>'; depth = 3; open_li = True
                else:
                    if depth == 3: li += '<ul>'; depth = 4
                    li += f'<li><a href="#{i}">{t}</a></li>'
            if open_li: li += '</li>' if depth == 3 else '</ul></li>'
            li += '</ul>'
        li += '</li>'
        items.append(li)
    langs = ('<div class="langs" role="group" aria-label="Language">'
             '<button type="button" data-set="ru" aria-pressed="false">RU</button>'
             '<button type="button" data-set="el" aria-pressed="false">ΕΛ</button>'
             '<button type="button" data-set="en" aria-pressed="false">EN</button></div>') if lang == 'ru' else ''
    nav = f'<nav class="l {lang}" lang="{lang}" aria-label="{LABEL[lang]}"><ul>{"".join(items)}</ul></nav>'
    return f'<div class="l {lang}" lang="{lang}">\n' + '\n'.join(main) + '\n</div>', nav, langs

def main():
    t = open(f'{ROOT}/src/template.html', encoding='utf8').read()
    mains, navs, langs = [], [], ''
    for l in LANGS:
        m, n, lg = build_lang(l); mains.append(m); navs.append(n); langs += lg
    html = t.replace('{{SIDE}}', langs + '\n' + '\n'.join(navs)).replace('{{MAIN}}', '\n'.join(mains))
    html = html.replace('{{SCRIPT}}', '<script>\n' + open(f'{ROOT}/src/site.js', encoding='utf8').read() + '</script>')
    # policy checks
    ru = re.search(r'<div class="l ru" lang="ru">.*?(?=<div class="l el")', html, re.S)
    ru = ru.group(0) if ru else ''
    for pat, why in [(r'wikipedia\.org', 'Wikipedia link in RU'), (r'youtu', 'YouTube link in RU'), (r'meduza|carnegie', 'undesirable org in RU'),
                     (r'seraiskiti', None)]:
        if why and re.search(pat, ru, re.I): errors.append(why)
    for pat in [r'Талал', r'Talalay', r'Ταλαλά', r'Talalai']:
        if re.search(pat, html): errors.append('Talalay mentioned: ' + pat)
    if 'seraiskiti@gmail.com' not in html: errors.append('skete e-mail missing')
    open(f'{ROOT}/index.html', 'w', encoding='utf8').write(html)
    print('index.html', len(html), 'bytes')
    for e in errors: print('WARN:', e)
    return 1 if errors else 0
if __name__ == '__main__': sys.exit(main())
