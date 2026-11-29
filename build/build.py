"""Builds the Muhsineen Farms website from site-source.html (design) and content/ (text and data edited in the CMS).
Usage:  python3 build/build.py [--preview]      (output in ./website)
On Cloudflare the domain comes from the SITE_URL build variable; branch builds are hidden previews."""
import os, re, sys, json, shutil, subprocess, html as H, datetime
from PIL import Image
from bs4 import BeautifulSoup
sys.path.insert(0, os.path.dirname(__file__))
from pages import PAGES, SITE_URL, SITE_NAME, url_for, ABOUT, SERVICES, PLACEHOLDER_URL
from js_transform import transform_js
import content as C
from texts import groups, find_fields, from_text
from admin_config import write_admin
from assets import make_logo_and_icons, make_og

SRC = 'site-source.html'
OUT = 'website'
TODAY = datetime.date(2026, 11, 28).isoformat()
# Cloudflare Workers Builds sets WORKERS_CI and WORKERS_CI_BRANCH. The site's address is the SITE_URL build variable.
ON_CLOUDFLARE = os.environ.get('WORKERS_CI') == '1' or os.environ.get('CF_PAGES') == '1'
BRANCH = os.environ.get('WORKERS_CI_BRANCH') or os.environ.get('CF_PAGES_BRANCH') or ''
_env_url = os.environ.get('SITE_URL', '').strip().rstrip('/')
SITE_URL = (_env_url or SITE_URL).rstrip('/')
PREVIEW = '--preview' in sys.argv or (ON_CLOUDFLARE and (BRANCH not in ('', 'main') or not _env_url))
if ON_CLOUDFLARE and not _env_url:
    print('NOTE: the SITE_URL build variable is not set, so this build is hidden from search engines. See docs/SETUP-GUIDE.md.')
if not _env_url and SITE_URL == PLACEHOLDER_URL and not PREVIEW:
    sys.exit('STOP: SITE_URL in build/pages.py is still the placeholder. Set your real domain, '
             'or run "python3 build/build.py --preview" for a preview build that search engines will ignore.')
try:
    PRODUCTS, JOBS, LEADERS, SETTINGS, TEXTS = C.products(), C.jobs(), C.leaders(), C.settings(), C.page_texts()
except C.ContentError as e:
    sys.exit(f'CONTENT ERROR: {e}')
WEBP = {}   # 'images/x.jpg' -> ('images/x.webp', 'images/x-800.webp' or None, width)
META = json.load(open('build/meta.json'))

src = open(SRC, encoding='utf-8').read()
css = src[src.index('<style>') + 7: src.index('</style>')]
js = src[src.index('<script>') + 8: src.index('</script>')]
body_html = src[src.index('<body'): src.index('<script>')] + '</body>'

# ---------- page texts from content/pages ----------
schema = json.load(open('build/page_schema.json', encoding='utf-8'))
_soup = BeautifulSoup(body_html, 'html.parser')
for name, label, root in groups(_soup):
    fields = find_fields(root)
    expected = [f['name'] for f in schema[name]['fields'] if f['name'].startswith('t')]
    if [k for k, *_ in fields] != expected:
        sys.exit(f'DESIGN/CONTENT MISMATCH in "{name}": run python3 build/extract_content.py after changing the design.')
    values = TEXTS.get(name, {})
    for key, el, lab, widget in fields:
        if key in values and values[key] is not None:
            styled = [st.get('class') for st in el.find_all('strong')]   # keep styling of bold labels
            el.clear(); el.append(BeautifulSoup(from_text(str(values[key])), 'html.parser'))
            for st, cls in zip(el.find_all('strong'), styled):
                if cls: st['class'] = cls
    if name.startswith(('about-', 'services-')) and name != 'services-shared':
        section, slug = ('about', name[6:]) if name.startswith('about-') else ('services', name[9:])
        m = META[section][slug]
        if values.get('banner_headline'):
            m['headline' if section == 'about' else 'title'] = values['banner_headline']
        if values.get('banner_text'): m['desc'] = values['banner_text']
# "Other services" cards repeat the overview cards: copy their text so each service is described once
overview = {a.get('data-sub'): a for a in _soup.select('#panel-services-overview .service-card')}
for card in _soup.select('.service-grid-4 .service-card'):
    src_card = overview.get(card.get('data-sub'))
    if src_card:
        for tag in ('h3', 'p'):
            card.find(tag).replace_with(BeautifulSoup(str(src_card.find(tag)), 'html.parser'))
body_html = str(_soup)

# ---------- products, vacancies, leaders and settings from content/ ----------
def _replace_const(code, name, value):
    start = code.index(f'const {name} = ')
    opener = code[start + len(f'const {name} = ')]
    end = code.index('];' if opener == '[' else '};', start) + 2
    return code[:start] + f'const {name} = ' + json.dumps(value, ensure_ascii=False, indent=2) + ';' + code[end:]
for _name, _val in [('PRODUCTS', PRODUCTS), ('JOBS', JOBS), ('LEADERS', LEADERS), ('DELIVERY_ZONES', SETTINGS['zones'])]:
    js = _replace_const(js, _name, _val)
js = re.sub(r"const WHATSAPP_NUMBER = '[^']*';", f"const WHATSAPP_NUMBER = {json.dumps(SETTINGS['whatsapp'])};", js)
js = re.sub(r"const PHONE_DISPLAY = '[^']*';", f"const PHONE_DISPLAY = {json.dumps(SETTINGS['phone_display'])};", js)
body_html = body_html.replace('+233 24 000 0000', H.escape(SETTINGS['phone_display']))

# ---------- shared CSS: buttons that became links must look identical ----------
css = css.replace('.footer button.foot-link', '.footer .foot-link')
css = css.replace('.legal-toc li button', '.legal-toc li a')
css = re.sub(r'\.breadcrumb button\b', '.breadcrumb a', css)
css += """
    /* Links that replaced buttons in the multi-page site */
    a.nav-link, a.dropdown-item, a.foot-link, a.btn-primary, a.btn-outline, a.btn-outline-dark, a.add-btn, .breadcrumb a, .legal-toc li a { text-decoration: none; }
    a.btn-outline { display: inline-flex; align-items: center; justify-content: center; }
    a.link-btn { display: inline; }
    .breadcrumb a { color: var(--gold-light); font-weight: 600; font-size: var(--text-sm); }
    .breadcrumb a:hover { text-decoration: underline; }
    .nav-link[aria-current="page"] { color: var(--primary); background: var(--primary-tint); }
    .notfound-links { display: flex; flex-wrap: wrap; gap: 12px; }
    .job-layout { display: grid; grid-template-columns: 1fr 340px; gap: 48px; align-items: start; }
    @media (max-width: 900px) { .job-layout { grid-template-columns: 1fr; gap: 28px; } }
    .job-body .section-title { text-align: left; }
    .job-body > p { color: var(--text-muted); margin-bottom: 22px; }
    .job-facts { position: sticky; top: 104px; }
    @media (max-width: 900px) { .job-facts { position: static; } }
    .job-facts-title { font-size: var(--text-lg); color: var(--primary-dark); margin-bottom: 14px; }
    .job-facts dl { display: grid; gap: 2px; margin-bottom: 20px; }
    .job-facts dt { font-size: var(--text-xs); font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-subtle); margin-top: 10px; }
    .job-facts dd { color: var(--text-main); font-weight: 500; }
    .job-apply-btn { width: 100%; }
    .job-facts-note { font-size: var(--text-sm); color: var(--text-muted); margin-top: 12px; }
    a.job-card-link { text-decoration: none; color: inherit; }
    a.job-card-link .btn-outline-dark { pointer-events: none; }
"""

LOGO_FILE = 'assets/img/logo.png'
SECTION_OF = {'home': 'home', 'products': 'products', 'sustainability': 'sustainability', 'careers': 'careers', 'privacy': None, 'terms': None}

def optimise_images():
    """WebP copies of every photo, plus an 800px version of large ones for phones."""
    for dp, dn, fn in os.walk(os.path.join(OUT, 'images')):
        for f in fn:
            ext = os.path.splitext(f)[1].lower()
            if ext not in ('.jpg', '.jpeg', '.png', '.webp') or f.endswith('-800.webp'): continue
            full = os.path.join(dp, f); rel = os.path.relpath(full, OUT).replace(os.sep, '/')
            im = Image.open(full).convert('RGB')
            if im.width > 2000: im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
            base = full[:-len(ext)]
            if ext == '.webp': base += '-opt'
            im.save(base + '.webp', 'WEBP', quality=72, method=6)
            small = None
            if im.width >= 1200:
                s = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
                s.save(base + '-800.webp', 'WEBP', quality=70, method=6)
                small = os.path.relpath(base + '-800.webp', OUT).replace(os.sep, '/')
            WEBP[rel] = (os.path.relpath(base + '.webp', OUT).replace(os.sep, '/'), small, im.width)
            if ext != '.webp': os.remove(full)

def sizes_for(img):
    cls = ' '.join(img.get('class', []))
    if any(c in cls for c in ('page-header-bg', 'pic-slide-bg', 'ambition-bg')): return '100vw'
    if img.find_parent(class_='split-media'): return '(max-width: 860px) 100vw, 50vw'
    return '(max-width: 760px) 100vw, 400px'

def rel_root(path):
    depth = path.count('/')
    return './' if depth == 0 else '../' * depth

def abs_url(path):
    return SITE_URL.rstrip('/') + '/' + path

def link(root, cur_path, page, sub=None, cat=None):
    folder, anchor = url_for(page, sub, cat)
    if folder == cur_path and anchor:
        return '#' + anchor
    return root + folder + ('#' + anchor if anchor else '')

def build_page(pg):
    root = rel_root(pg['path'])
    soup = BeautifulSoup(body_html, 'html.parser')
    body = soup.body
    main = soup.find('main')
    src_key = pg['src'] if isinstance(pg['src'], str) else pg['src'][0]
    sub = None if isinstance(pg['src'], str) else pg['src'][1]

    # keep only this page's content
    if pg.get('custom_main'):
        for view in main.find_all('div', class_='page-view', recursive=False): view.decompose()
        main.append(BeautifulSoup(pg['custom_main'], 'html.parser'))
    for view in ([] if pg.get('custom_main') else main.find_all('div', class_='page-view', recursive=False)):
        if view.get('id') != f'page-{src_key}':
            view.decompose()
        else:
            view['class'] = ['page-view', 'active']
            if src_key == 'about':
                for panel in view.find_all('div', class_='about-subpage-panel'):
                    if panel.get('id') != f'panel-about-{sub}': panel.decompose()
                    else: panel['class'] = ['about-subpage-panel', 'active']
                m = META['about'][sub]
                view.find(id='about-header-img')['src'] = m['photo']
                view.find(id='about-dynamic-title').string = m.get('headline') or m['title']
                view.find(id='about-dynamic-sub').string = m['desc']
            if src_key == 'services':
                for panel in view.find_all('div', class_='service-panel'):
                    if panel.get('id') != f'panel-services-{sub}': panel.decompose()
                    else: panel['class'] = ['service-panel', 'active']
                m = META['services'][sub]
                view.find(id='services-header-img')['src'] = m['photo']
                view.find(id='services-title').string = m['title']
                view.find(id='services-sub').string = m['desc']
            # breadcrumb rebuilt from the page catalogue
            crumb = view.find('div', class_='breadcrumb')
            if crumb:
                parts = [f'<a href="{root}">Home</a>']
                for label, target in pg['crumbs']:
                    parts.append(f'<a href="{root}{target}">{H.escape(label)}</a>' if target else f'<span aria-current="page">{H.escape(label)}</span>')
                crumb.clear()
                crumb.append(BeautifulSoup(' &rsaquo; '.join(parts), 'html.parser'))
                crumb.name = 'nav'; crumb['aria-label'] = 'Breadcrumb'

    # every data-nav button/link becomes a real link
    for el in soup.find_all(attrs={'data-nav': True}):
        href = link(root, pg['path'], el['data-nav'], el.get('data-sub'), el.get('data-cat'))
        if el.name == 'button':
            el.name = 'a'
            el.attrs.pop('type', None)
        el['href'] = href
        for a in ('data-nav', 'data-sub', 'data-cat'):
            el.attrs.pop(a, None)

    # current section highlighted in the menu
    section = pg.get('section') or (src_key if src_key in ('home', 'about', 'services', 'products', 'sustainability', 'careers') else None)
    for nl in soup.select('.nav-link'):
        nl['class'] = [c for c in nl.get('class', []) if c != 'active']
        if section and nl.get('href', '').rstrip('#') == root + url_for(section)[0]:
            nl['aria-current'] = 'page'

    # logo as a shared file; asset paths relative to the site root
    for img in soup.find_all('img', src=re.compile(r'^data:image/png')):
        img['src'] = LOGO_FILE; img['width'] = '360'; img['height'] = '187'
    for img in soup.find_all('img', src=True):
        if img['src'] in WEBP:
            webp, small, width = WEBP[img['src']]
            img['src'] = webp
            if small:
                img['srcset'] = f'{root}{small} 800w, {root}{webp} {width}w'
                img['sizes'] = sizes_for(img)
                img['srcset'] = img['srcset']
    slides = soup.select('.pic-slide img.pic-slide-bg')
    for i, img in enumerate(slides):
        if i == 0: continue
        img['data-src'] = root + img['src']; del img['src']
        if img.get('srcset'): img['data-srcset'] = img['srcset']; del img['srcset']
        img.attrs.pop('loading', None)
    for tag in soup.find_all(src=True):
        if tag['src'].startswith(('images/', 'assets/')): tag['src'] = root + tag['src']
    for tag in soup.find_all(href=True):
        if tag['href'].startswith(('images/', 'assets/')): tag['href'] = root + tag['href']

    body['data-page'] = pg.get('data_page', src_key)
    body['data-root'] = root
    if src_key == 'careers': body['data-jobs-posted'] = TODAY

    # head
    og_img = abs_url(f"assets/og/{pg['key']}.jpg")
    canonical = abs_url(pg['path'])
    ld = [{'@context': 'https://schema.org', '@type': 'Organization', '@id': abs_url('#organization'), 'name': 'Muhsineen Farms Ltd',
           'url': abs_url(''), 'logo': abs_url(LOGO_FILE), 'foundingDate': '2024',
           'address': {'@type': 'PostalAddress', 'addressLocality': 'Kwame Danso', 'addressRegion': 'Bono East', 'addressCountry': 'GH'},
           'description': PAGES[0]['desc']}]
    if pg['key'] == 'home':
        ld.append({'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE_NAME, 'url': abs_url('')})
    if pg['crumbs']:
        items = [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': abs_url('')}]
        for i, (label, target) in enumerate(pg['crumbs'], start=2):
            items.append({'@type': 'ListItem', 'position': i, 'name': label, 'item': abs_url(target if target else pg['path'])})
        ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items})
    ld += pg.get('extra_ld', [])
    ld_html = '\n'.join(f'  <script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    hero = WEBP.get('images/hero-goats.jpg')
    preload = (f'\n  <link rel="preload" as="image" href="{root}{hero[0]}" imagesrcset="{root}{hero[1]} 800w, {root}{hero[0]} {hero[2]}w" imagesizes="100vw" fetchpriority="high">'
               if pg['key'] == 'home' and hero else '')
    legacy = ''
    if pg['key'] == 'home':
        # old single-page links such as #services-training keep working
        legacy_map = {}
        for slug, folder in ABOUT.items(): legacy_map[f'about-{slug}'] = folder
        for slug, folder in SERVICES.items(): legacy_map[f'services-{slug}'] = folder
        legacy_map.update({'about': 'about/', 'services': 'services/', 'products': 'products/', 'products-goats': 'products/#goats',
                           'products-crops': 'products/#crops', 'sustainability': 'sustainability/', 'careers': 'work-for-us/',
                           'privacy': 'privacy-policy/', 'terms': 'terms-of-use/', 'team': 'about/leadership/'})
        legacy = """
  <script>
    (function () {
      var h = location.hash.slice(1); if (!h || h.indexOf('=') > -1) return;
      var map = """ + json.dumps(legacy_map) + """;
      var target = map[h];
      if (!target) { var m = h.match(/^(sustainability|careers|privacy|terms)-(.+)$/);
        if (m) target = { sustainability: 'sustainability/', careers: 'work-for-us/', privacy: 'privacy-policy/', terms: 'terms-of-use/' }[m[1]] + '#' + h; }
      if (target) location.replace(target);
    })();
  </script>"""
    noindex = '\n  <meta name="robots" content="noindex">' if PREVIEW else ''
    head = f"""<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{H.escape(pg['title'])}</title>
  <meta name="description" content="{H.escape(pg['desc'])}">
  <link rel="canonical" href="{canonical}">{noindex}
  <meta name="theme-color" content="#052e16">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{SITE_NAME}">
  <meta property="og:locale" content="en_GH">
  <meta property="og:title" content="{H.escape(pg['title'].split(' | ')[0])}">
  <meta property="og:description" content="{H.escape(pg['desc'])}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{H.escape(pg['og_title'])} | Muhsineen Farms">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{H.escape(pg['title'].split(' | ')[0])}">
  <meta name="twitter:description" content="{H.escape(pg['desc'])}">
  <meta name="twitter:image" content="{og_img}">
  <link rel="icon" type="image/png" sizes="32x32" href="{root}assets/img/favicon-32.png">
  <link rel="apple-touch-icon" href="{root}assets/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{root}assets/css/site.css">{preload}
{ld_html}{legacy}
</head>"""
    page_body = str(body).replace('</body>', f'  <script src="{root}assets/js/site.js"></script>\n</body>')
    return f'<!DOCTYPE html>\n<html lang="en">\n{head}\n{page_body}\n</html>\n'

def job_pages():
    CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 5 5 9-10"/></svg>'
    types = {'Full-time': 'FULL_TIME', 'Seasonal': 'TEMPORARY', 'Attachment': 'INTERN', 'Part-time': 'PART_TIME'}
    out = []
    for j in JOBS:
        path = f"work-for-us/{j['id']}/"
        e = H.escape
        lis = lambda items: '\n'.join(f'                <li>{CHECK}<span>{e(x)}</span></li>' for x in items)
        others = '\n'.join(f'''            <a class="job-card job-card-link" href="../{o['id']}/">
              <div><h3>{e(o['title'])}</h3><div class="job-meta"><span>{e(o['department'])}</span><span>{e(o['location'])}</span><span>{e(o['type'])}</span></div></div>
              <span class="btn-outline-dark">View Role</span>
            </a>''' for o in JOBS if o['id'] != j['id'])
        main = f'''
    <div class="page-view active">
      <section class="page-header has-photo">
        <img aria-hidden="true" src="images/careers.jpg" width="1600" height="640" alt="" class="page-header-bg" decoding="async" data-focus="left">
        <div class="container">
          <nav class="breadcrumb" aria-label="Breadcrumb"><a href="../../">Home</a> &rsaquo; <a href="../">Work for Us</a> &rsaquo; <a href="../#careers-vacancies">Vacancies</a> &rsaquo; <span aria-current="page">{e(j['title'])}</span></nav>
          <h1>{e(j['title'])}</h1>
          <p>{e(j['summary'])}</p>
        </div>
      </section>
      <section class="section">
        <div class="container job-layout">
          <article class="job-body">
            <span class="section-tag">{e(j['level'])}</span>
            <h2 class="section-title">About the Role</h2>
            <p>{e(j['summary'])}</p>
            <h3 class="matter-heading">Key responsibilities</h3>
            <ul class="offer-list">
{lis(j['duties'])}
            </ul>
            <h3 class="matter-heading">Requirements</h3>
            <ul class="offer-list">
{lis(j['requirements'])}
            </ul>
          </article>
          <aside class="corp-card job-facts" aria-labelledby="job-facts-title">
            <h2 id="job-facts-title" class="job-facts-title">Job Details</h2>
            <dl>
              <dt>Department</dt><dd>{e(j['department'])}</dd>
              <dt>Location</dt><dd>{e(j['location'])}, Bono East, Ghana</dd>
              <dt>Employment type</dt><dd>{e(j['type'])}</dd>
              <dt>Career path</dt><dd>{e(j['level'])}</dd>
              <dt>Closing date</dt><dd>{e(j['closing'])}</dd>
            </dl>
            <a class="btn-primary job-apply-btn" href="../?apply={e(j['id'])}#careers-apply">Apply for This Role</a>
            <p class="job-facts-note">Apply online with your CV. Muhsineen Farms never charges a fee at any stage of recruitment.</p>
          </aside>
        </div>
      </section>
      <section class="section alt-bg">
        <div class="container">
          <div class="section-header">
            <span class="section-tag">Vacancies</span>
            <h2 class="section-title">Other Openings</h2>
          </div>
          <div class="job-list">
{others}
          </div>
          <div class="section-actions"><a class="btn-outline-dark" href="../#careers-vacancies">View All Vacancies</a></div>
        </div>
      </section>
    </div>
'''
        desc_html = f"<p>{e(j['summary'])}</p><p><strong>Key responsibilities</strong></p><ul>{''.join(f'<li>{e(x)}</li>' for x in j['duties'])}</ul><p><strong>Requirements</strong></p><ul>{''.join(f'<li>{e(x)}</li>' for x in j['requirements'])}</ul>"
        posting = {'@context': 'https://schema.org', '@type': 'JobPosting', 'title': j['title'], 'description': desc_html,
                   'identifier': {'@type': 'PropertyValue', 'name': 'Muhsineen Farms Ltd', 'value': j['id']},
                   'datePosted': TODAY, 'employmentType': types.get(j['type'], 'OTHER'),
                   'hiringOrganization': {'@type': 'Organization', 'name': 'Muhsineen Farms Ltd', 'sameAs': abs_url(''), 'logo': abs_url(LOGO_FILE)},
                   'jobLocation': {'@type': 'Place', 'address': {'@type': 'PostalAddress',
                        'addressLocality': 'Shafa' if 'Shafa' in j['location'] else 'Kwame Danso', 'addressRegion': 'Bono East', 'addressCountry': 'GH'}},
                   'directApply': True}
        summary = j['summary'] if len(j['summary']) <= 150 else j['summary'][:147].rsplit(' ', 1)[0] + '...'
        out.append(dict(key=f"job-{j['id']}", src='careers', section='careers', data_page='job', path=path,
                        title=f"{j['title']} | Muhsineen Farms Careers"[:70] if len(f"{j['title']} | Muhsineen Farms Careers") <= 60 else f"{j['title']} | Muhsineen Farms",
                        desc=f"{summary} {j['location']}, Ghana. {j['type']}."[:160],
                        og_bg='images/careers.jpg', og_kicker='Vacancy', og_title=j['title'],
                        crumbs=[('Work for Us', 'work-for-us/'), (j['title'], None)], custom_main=main, extra_ld=[posting]))
    return out

def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(f'{OUT}/assets/css'); os.makedirs(f'{OUT}/assets/js'); os.makedirs(f'{OUT}/assets/img'); os.makedirs(f'{OUT}/assets/og')
    shutil.copytree('images', f'{OUT}/images')
    optimise_images()
    open(f'{OUT}/assets/css/site.css', 'w', encoding='utf-8').write(css.strip() + '\n')
    site_js = transform_js(js)
    for orig, (webp, small, w) in WEBP.items():
        site_js = site_js.replace('"' + orig + '"', '"' + webp + '"').replace("'" + orig + "'", "'" + webp + "'")
    open(f'{OUT}/assets/js/site.js', 'w', encoding='utf-8').write('/* Muhsineen Farms website script */\n' + site_js.lstrip())
    all_pages = PAGES + job_pages()
    for pg in all_pages:
        d = os.path.join(OUT, pg['path'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(build_page(pg))
    make_logo_and_icons(OUT)
    for pg in all_pages:
        make_og(OUT, pg['key'], pg['og_bg'], pg['og_kicker'], pg['og_title'])
    # sitemap + robots
    urls = '\n'.join(f'  <url><loc>{abs_url(pg["path"])}</loc><lastmod>{TODAY}</lastmod><priority>{"1.0" if pg["key"]=="home" else "0.8" if pg["path"].count("/")==1 else "0.6"}</priority></url>' for pg in all_pages)
    open(f'{OUT}/sitemap.xml', 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    robots = 'User-agent: *\nAllow: /\n'
    open(f'{OUT}/robots.txt', 'w').write(robots + f'\nSitemap: {abs_url("sitemap.xml")}\n')
    # 404 page: same layout, served by the host for unknown addresses
    nf = dict(key='404', src='home', path='', title='Page Not Found | Muhsineen Farms', desc='The page you were looking for could not be found.',
              og_bg=None, og_kicker='', og_title='Page Not Found', crumbs=[])
    html404 = build_page(nf)
    a = html404.index('<main'); a = html404.index('>', a) + 1; b = html404.index('</main>')
    html404 = html404[:a] + '''
    <div class="page-view active">
      <section class="page-header">
        <div class="container">
          <h1>Page Not Found</h1>
          <p>Sorry, we could not find that page. It may have moved when our website was updated.</p>
        </div>
      </section>
      <section class="section">
        <div class="container notfound-links">
          <a class="btn-primary" href="/">Go to the Homepage</a>
          <a class="btn-outline-dark" href="/products/">Shop Goats &amp; Crops</a>
          <a class="btn-outline-dark" href="/services/">Our Services</a>
          <a class="btn-outline-dark" href="/work-for-us/">Work for Us</a>
        </div>
      </section>
    </div>
  ''' + html404[b:]
    # absolute paths: the host serves 404.html from any folder
    html404 = html404.replace('href="./', 'href="/').replace('src="./', 'src="/').replace('data-root="./"', 'data-root="/"')
    html404 = html404.replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n  <link rel="x-canonical"')
    html404 = re.sub(r'\n  <link rel="preload"[^>]*>', '', html404)
    html404 = re.sub(r'\n  <script>\n    \(function \(\) \{\n      var h = location.hash.*?</script>', '', html404, flags=re.S)
    open(f'{OUT}/404.html', 'w', encoding='utf-8').write(html404)
    write_admin(OUT, schema, PREVIEW, SITE_URL)
    open(f'{OUT}/_headers', 'w').write("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN

/admin/*
  Cache-Control: no-cache
  X-Robots-Tag: noindex

/assets/*
  Cache-Control: public, max-age=3600
""")
    print('pages built:', len(all_pages), '+ 404', '(PREVIEW: not indexable)' if PREVIEW else '(launch build)')

if __name__ == '__main__':
    build()
