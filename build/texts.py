"""Finds the editable text on each page so it can be edited in the CMS and written back by the build.

Both the one-time extraction and every build use find_fields(), so a field's key always points
at the same element. If the page design changes, re-run build/extract_content.py."""
import re, html as H
from bs4 import NavigableString, Tag, BeautifulSoup

INLINE_OK = {'strong', 'em', 'br', 'mark'}
SKIP_INSIDE = ('.service-grid-4', 'details', 'form', 'dialog', 'nav', '.erp-preview', '#cart-drawer',
               '.breadcrumb', '.legal-toc', '.job-filters', '.footer-bottom', '.mf-slider-bar', '.header-actions',
               '.hero-actions', '.section-actions', '.dropdown-menu')

def _simple(el):
    for d in el.descendants:
        if isinstance(d, Tag):
            if d.name not in INLINE_OK: return False
            if d.name == 'mark' and 'fill-in' not in d.get('class', []): return False
    return bool(el.get_text(strip=True))

def _candidate(el):
    if el.get('id') or el.find(attrs={'id': True}): return False
    cls = el.get('class', [])
    if el.name in ('h1', 'h2', 'h3', 'p', 'li', 'dd'): return _simple(el)
    if any(c in cls for c in ('section-tag', 'slide-kicker', 'target-label', 'timeline-phase', 'segment-cta', 'pillar-more')): return _simple(el)
    if el.name == 'strong' and el.parent and 'target-item' in el.parent.get('class', []): return _simple(el)
    if el.name == 'span' and el.parent and el.parent.name == 'li' and 'matter-no' not in cls and not el.get('class'): return _simple(el)
    return False

def _excluded(el, root):
    for sel in SKIP_INSIDE:
        for anc in root.select(sel):
            if anc is el or anc in el.parents: return True
    return False

def _context(el):
    sec = el.find_parent('section')
    if el.find_parent(class_='pic-slide'):
        slides = el.find_parent(class_='mf-hero-slider').select('.pic-slide')
        return f"Slider {slides.index(el.find_parent(class_='pic-slide')) + 1}"
    if sec is None: return 'Footer' if el.find_parent('footer') else 'Page'
    if 'page-header' in sec.get('class', []): return 'Banner'
    if el.find_parent(class_='legal-section'):
        h = el.find_parent(class_='legal-section').find('h2'); return H.unescape(h.get_text(strip=True))
    tag = sec.select_one('.section-tag'); h2 = sec.find('h2')
    return (tag or h2).get_text(' ', strip=True) if (tag or h2) else 'Section'

def to_text(el):
    out = []
    for c in el.children:
        if isinstance(c, NavigableString): out.append(str(c))
        elif c.name == 'br': out.append('\n')
        elif c.name == 'strong': out.append('**' + c.get_text() + '**')
        elif c.name == 'em': out.append('*' + c.get_text() + '*')
        elif c.name == 'mark': out.append(c.get_text())
    return re.sub(r'[ \t]*\n[ \t]*', '\n', re.sub(r'[ \t\r]+', ' ', ''.join(out).replace('\n', '\x00'))).replace('\x00', '\n').strip()

def from_text(text):
    """Plain text with **bold**, *italic*, line breaks and [placeholders] back to HTML."""
    s = H.escape(text.strip(), quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)', r'<em>\1</em>', s)
    s = re.sub(r'\[([^\]\n]{2,90})\]', r'<mark class="fill-in">[\1]</mark>', s)
    return s.replace('\n', '<br>')

def find_fields(root):
    """[(key, element, label, widget)] for one page section, in document order."""
    fields, taken, counters = [], [], {}
    for el in root.find_all(True):
        if any(t in el.parents for t in taken): continue
        if not _candidate(el) or _excluded(el, root): continue
        taken.append(el)
        ctx = _context(el)
        kind = {'h1': 'Main heading', 'h2': 'Heading', 'h3': 'Subheading'}.get(el.name)
        if not kind:
            cls = el.get('class', [])
            if 'section-tag' in cls or 'slide-kicker' in cls or 'target-label' in cls or 'timeline-phase' in cls: kind = 'Small label'
            elif 'segment-cta' in cls or 'pillar-more' in cls: kind = 'Link text'
            elif el.name in ('li', 'span', 'dd'): kind = 'List item'
            elif el.name == 'strong': kind = 'Highlight'
            else: kind = 'Paragraph'
        n = counters[(ctx, kind)] = counters.get((ctx, kind), 0) + 1
        label = f"{ctx} › {kind}" + ('' if kind == 'Main heading' else f" {n}")
        text = to_text(el)
        widget = 'text' if (el.name in ('p', 'li', 'dd', 'span') and len(text) > 60) or '\n' in text else 'string'
        fields.append((f't{len(fields) + 1:03d}', el, label, widget))
    return fields

def groups(soup):
    """(file name, CMS label, root element) for every editable section of the site."""
    out = []
    def add(name, label, el):
        if el is not None: out.append((name, label, el))
    add('home', 'Home page', soup.find(id='page-home'))
    for panel in soup.select('#page-about .about-subpage-panel'):
        slug = panel['id'].replace('panel-about-', '')
        add(f'about-{slug}', 'About › ' + slug.replace('-', ' ').title().replace('Shariah', "Shari'ah"), panel)
    for panel in soup.select('#page-services .service-panel'):
        slug = panel['id'].replace('panel-services-', '')
        add(f'services-{slug}', 'Services › ' + slug.replace('-', ' ').title(), panel)
    add('services-shared', 'Services › Closing banner (all service pages)', soup.select_one('#page-services .services-cta'))
    for key, label in [('products', 'Products page'), ('sustainability', 'Sustainability'), ('careers', 'Work for Us'),
                       ('privacy', 'Privacy Policy'), ('terms', 'Terms of Use')]:
        add(key, label, soup.find(id=f'page-{key}'))
    add('footer', 'Footer', soup.find('footer'))
    return out
