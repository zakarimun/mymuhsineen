"""One-time (or after a design change): writes the current text and data of site-source.html into content/.
Run from the project folder:  python3 build/extract_content.py"""
import os, re, sys, json, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from bs4 import BeautifulSoup
from texts import groups, find_fields, to_text

SRC = 'site-source.html'
src = open(SRC, encoding='utf-8').read()

def js_value(name):
    js = "const s=require('fs').readFileSync(process.argv[1],'utf8');const i=s.indexOf('const %s = ');" \
         "let j=s.indexOf(s[i+%d]==='['?'];':'};',i);console.log(JSON.stringify(eval('('+s.slice(i+%d,j+1)+')')));" % (name, len(name)+9, len(name)+9)
    return json.loads(subprocess.check_output(['node', '-e', js, SRC]))

def slug(t): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', t.lower())).strip('-')
def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(data, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); open(path, 'a').write('\n')

# settings
wa = re.search(r"const WHATSAPP_NUMBER = '([^']*)'", src).group(1)
ph = re.search(r"const PHONE_DISPLAY = '([^']*)'", src).group(1)
write('content/settings/contact.json', {'whatsapp_number': wa, 'phone_display': ph})
write('content/settings/delivery.json', {'zones': [{'label': z['label'], 'base_fee': z['baseFee'], 'per_kg': z['perKg'], 'default': bool(z.get('default'))} for z in js_value('DELIVERY_ZONES')]})

# products
for i, p in enumerate(js_value('PRODUCTS')):
    write(f"content/products/{slug(p['name'])}.json", {
        'name': p['name'], 'category': p['cat'], 'type_label': p['breed'], 'badge': p['badge'],
        'size_text': p['weight'], 'weight_kg': p['weightKg'], 'age_text': p['age'], 'price': p['price'],
        'featured': bool(p.get('featured')), 'image': ('/' + p['image']) if p.get('image') else '',
        'description': p['desc'], 'order': (i + 1) * 10})

# vacancies
for i, j in enumerate(js_value('JOBS')):
    write(f"content/jobs/{j['id']}.json", {
        'title': j['title'], 'career_path': j['level'], 'department': j['department'], 'location': j['location'],
        'employment_type': j['type'], 'closing': j['closing'], 'summary': j['summary'],
        'responsibilities': j['duties'], 'requirements': j['requirements'], 'order': (i + 1) * 10})

# leaders (photos start empty: the silhouette shows until a portrait is uploaded)
for i, l in enumerate(js_value('LEADERS')):
    write(f"content/leaders/{slug(l['name'])}.json", {
        'name': l['name'], 'role': l['role'], 'initials': l['initials'], 'photo': '',
        'bio': l['bio'], 'expertise': l['tags'], 'order': (i + 1) * 10})

# page texts + schema
meta = json.load(open('build/meta.json'))
soup = BeautifulSoup(src[src.index('<body'):src.index('<script>')] + '</body>', 'html.parser')
schema = {}
for name, label, root in groups(soup):
    fields = find_fields(root)
    values, sfields = {}, []
    if name.startswith('about-') or name.startswith('services-') and name != 'services-shared':
        m = meta['about' if name.startswith('about-') else 'services'][name.split('-', 1)[1]]
        values['banner_headline'] = m.get('headline') or m['title']; values['banner_text'] = m['desc']
        sfields += [{'name': 'banner_headline', 'label': 'Banner › Main heading', 'widget': 'string'},
                    {'name': 'banner_text', 'label': 'Banner › Introduction', 'widget': 'text'}]
    for key, el, lab, widget in fields:
        values[key] = to_text(el); sfields.append({'name': key, 'label': lab, 'widget': widget})
    write(f'content/pages/{name}.json', values)
    schema[name] = {'label': label, 'fields': sfields}
json.dump(schema, open('build/page_schema.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('content written:', {d: len(os.listdir('content/' + d)) for d in os.listdir('content')})
