"""Reads content/ (edited through the CMS) and turns it into what the site needs."""
import os, json, glob

class ContentError(Exception):
    pass

def _load(path):
    try:
        return json.load(open(path, encoding='utf-8'))
    except Exception as e:
        raise ContentError(f'{path}: {e}')

def _items(folder):
    out = []
    for path in sorted(glob.glob(f'content/{folder}/*.json')):
        d = _load(path); d['_id'] = os.path.splitext(os.path.basename(path))[0]; out.append(d)
    return sorted(out, key=lambda d: (d.get('order') if isinstance(d.get('order'), (int, float)) else 9999, d['_id']))

def _img(p):
    return (p or '').strip().lstrip('/')

def _need(d, keys, what):
    missing = [k for k in keys if d.get(k) in (None, '', [])]
    if missing: raise ContentError(f"{what} '{d.get('_id')}' is missing: {', '.join(missing)}")

def products():
    out = []
    for p in _items('products'):
        if p.get('hidden'): continue
        _need(p, ['name', 'category', 'price', 'description'], 'Product')
        out.append({'id': p['_id'], 'name': p['name'], 'cat': p['category'], 'breed': p.get('type_label', ''),
                    'weight': p.get('size_text', ''), 'weightKg': float(p.get('weight_kg') or 0), 'age': p.get('age_text', ''),
                    'price': float(p['price']) if float(p['price']) % 1 else int(p['price']), 'featured': bool(p.get('featured')),
                    'physical': True, 'image': _img(p.get('image')), 'badge': p.get('badge', ''), 'desc': p['description']})
    return out

def jobs():
    out = []
    for j in _items('jobs'):
        if j.get('hidden'): continue
        _need(j, ['title', 'career_path', 'department', 'location', 'employment_type', 'summary', 'responsibilities', 'requirements'], 'Vacancy')
        out.append({'id': j['_id'], 'title': j['title'], 'level': j['career_path'], 'department': j['department'],
                    'location': j['location'], 'type': j['employment_type'], 'closing': j.get('closing') or 'Open until filled',
                    'summary': j['summary'], 'duties': list(j['responsibilities']), 'requirements': list(j['requirements'])})
    return out

def leaders():
    out = []
    for l in _items('leaders'):
        if l.get('hidden'): continue
        _need(l, ['name', 'role', 'bio'], 'Leader')
        initials = l.get('initials') or ''.join(w[0] for w in l['name'].split()[:2]).upper()
        out.append({'photo': _img(l.get('photo')), 'initials': initials, 'name': l['name'], 'role': l['role'],
                    'bio': l['bio'], 'tags': list(l.get('expertise') or [])})
    return out

def settings():
    c = _load('content/settings/contact.json'); d = _load('content/settings/delivery.json')
    zones = []
    for i, z in enumerate(d['zones']):
        base, per = z.get('base_fee') or 0, z.get('per_kg') or 0
        fee = 'GHS 0' if not base and not per else f'Base GHS {base:g} + GHS {per:g}/kg' if per else f'GHS {base:g}'
        zones.append({'id': f'zone{i + 1}', 'label': f"{z['name']} ({fee})", 'baseFee': base, 'perKg': per, 'default': bool(z.get('default'))})
    if zones and not any(z['default'] for z in zones): zones[0]['default'] = True
    number = ''.join(ch for ch in str(c.get('whatsapp_number', '')) if ch.isdigit())
    return {'whatsapp': number, 'phone_display': c.get('phone_display', ''), 'zones': zones}

def page_texts():
    return {os.path.splitext(os.path.basename(p))[0]: _load(p) for p in glob.glob('content/pages/*.json')}
