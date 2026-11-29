"""Writes website/admin/: the content editor (Sveltia CMS) that staff use at yoursite/admin/."""
import os, yaml

SVELTIA_VERSION = '0.266.0'   # pinned; upgrade deliberately after testing
# Integrity hash of that exact file. If you change SVELTIA_VERSION, update this too (see docs/SETUP-GUIDE.md).
SVELTIA_SRI = 'sha384-MvIc9V6dpnf1+8gMj6610BmYWClYbpAyg810CA5ad7jCJmLlpGsOZTJOpOewp0wn'
FMT = 'To make words bold, put two asterisks on each side: `**like this**`. Text in square brackets is highlighted on the website as still to be completed.'

def _repo():
    """GitHub repository in owner/name form, from the CMS_REPO build variable."""
    repo = os.environ.get('CMS_REPO', '').strip()
    url = os.environ.get('REPOSITORY_URL', '')
    if not repo and 'github.com' in url:
        repo = url.split('github.com')[-1].strip(':/').removesuffix('.git')
    return repo or 'OWNER/REPOSITORY'

def _f(name, label, widget='string', required=True, hint=None, **kw):
    d = {'name': name, 'label': label, 'widget': widget}
    if not required: d['required'] = False
    if hint: d['hint'] = hint
    d.update(kw); return d

ORDER = _f('order', 'Display order', 'number', required=False, value_type='int', default=100, hint='Lower numbers appear first.')
def HIDDEN(label): return _f('hidden', label, 'boolean', required=False, default=False)

def _backend():
    backend = {'name': 'github', 'repo': _repo(), 'branch': 'main'}
    if os.environ.get('CMS_AUTH_URL'):           # Sveltia CMS Authenticator (Cloudflare Worker) for GitHub sign-in
        backend['base_url'] = os.environ['CMS_AUTH_URL'].strip().rstrip('/')
    backend['commit_messages'] = {'create': 'Add {{collection}} “{{slug}}”', 'update': 'Update {{collection}} “{{slug}}”',
                                  'delete': 'Delete {{collection}} “{{slug}}”', 'uploadMedia': 'Upload “{{path}}”'}
    return backend

def config(schema, site_url):
    collections = [
        {'name': 'products', 'label': 'Products', 'label_singular': 'Product', 'folder': 'content/products',
         'description': 'Goats and crops shown on the Products page. Prices are in Ghana cedis.',
         'format': 'json', 'extension': 'json', 'create': True, 'delete': True, 'identifier_field': 'name', 'slug': '{{slug}}',
         'summary': '{{name}}  ·  GHS {{price}}', 'sortable_fields': ['order', 'name', 'price'], 'editor': {'preview': False},
         'fields': [
            _f('name', 'Product name', hint='For example: Boer-Cross Breeding Doe'),
            _f('category', 'Category', 'select', options=[{'label': 'Goats', 'value': 'goats'}, {'label': 'Crops', 'value': 'crops'}]),
            _f('price', 'Price (GHS)', 'number', value_type='float', min=0),
            _f('description', 'Short description', 'text'),
            _f('type_label', 'Breed or crop type', required=False, hint='Small label above the name, e.g. "WAD Goat" or "Maize".'),
            _f('badge', 'Badge', required=False, hint='Short tag on the card, e.g. "Breeding Stock" or "Grain".'),
            _f('size_text', 'Size or weight (as shown)', required=False, hint='e.g. "18 - 22 kg" or "50 kg Bag".'),
            _f('weight_kg', 'Weight for delivery (kg)', 'number', value_type='float', min=0, default=0,
               hint='Used to calculate the delivery fee. Use 0 if not applicable.'),
            _f('age_text', 'Age or batch', required=False, hint='e.g. "10 months" or "Current Harvest".'),
            _f('image', 'Photo', 'image', required=False, hint='Shown when the product is featured on the homepage. Landscape photos work best.'),
            _f('featured', 'Feature on the homepage', 'boolean', required=False, default=False, hint='Up to three featured products look best.'),
            HIDDEN('Hide from the website (e.g. out of stock)'), ORDER]},
        {'name': 'jobs', 'label': 'Vacancies', 'label_singular': 'Vacancy', 'folder': 'content/jobs',
         'description': 'Open positions on the Work for Us page. Each vacancy gets its own page and appears in Google job search. '
                        'Tick "Position filled" or delete the vacancy as soon as it is no longer open.',
         'format': 'json', 'extension': 'json', 'create': True, 'delete': True, 'identifier_field': 'title', 'slug': '{{slug}}',
         'summary': '{{title}}  ·  {{location}}', 'sortable_fields': ['order', 'title'], 'editor': {'preview': False},
         'fields': [
            _f('title', 'Job title'),
            _f('career_path', 'Career path', 'select', options=['Professional', 'Farm & Field', 'Graduate & Attachment']),
            _f('department', 'Department'),
            _f('location', 'Location', hint='e.g. "Shafa Farm" or "Kwame Danso Office".'),
            _f('employment_type', 'Employment type', 'select', options=['Full-time', 'Part-time', 'Seasonal', 'Attachment']),
            _f('closing', 'Closing date', required=False, default='Open until filled', hint='e.g. "31 January 2027" or "Open until filled".'),
            _f('summary', 'Summary', 'text', hint='One or two sentences describing the role.'),
            _f('responsibilities', 'Key responsibilities', 'list', label_singular='responsibility', field=_f('item', 'Responsibility')),
            _f('requirements', 'Requirements', 'list', label_singular='requirement', field=_f('item', 'Requirement')),
            HIDDEN('Position filled (hide from the website)'), ORDER]},
        {'name': 'leaders', 'label': 'Leaders', 'label_singular': 'Leader', 'folder': 'content/leaders',
         'description': 'The leadership team on About Us › Our Leaders.',
         'format': 'json', 'extension': 'json', 'create': True, 'delete': True, 'identifier_field': 'name', 'slug': '{{slug}}',
         'summary': '{{name}}  ·  {{role}}', 'sortable_fields': ['order', 'name'], 'editor': {'preview': False},
         'fields': [
            _f('name', 'Full name'), _f('role', 'Job title'),
            _f('photo', 'Portrait photo', 'image', required=False,
               hint='Portrait (upright) photo, about 800 × 1120 pixels, plain background, face in the upper half. Leave empty to show a silhouette.'),
            _f('bio', 'Profile', 'text'),
            _f('expertise', 'Areas of expertise', 'list', required=False, label_singular='area of expertise', field=_f('item', 'Area')),
            _f('initials', 'Initials', required=False, hint='Optional. Worked out from the name if left empty.'),
            HIDDEN('Hide from the website'), ORDER]},
        {'name': 'settings', 'label': 'Contact & Delivery', 'editor': {'preview': False},
         'description': 'Phone and WhatsApp details, and delivery fees used in the order basket.',
         'files': [
            {'name': 'contact', 'label': 'Contact details', 'file': 'content/settings/contact.json', 'fields': [
                _f('whatsapp_number', 'WhatsApp number for orders and enquiries',
                   hint='International format with country code and no spaces or +, e.g. 233241234567.', pattern=['^233\\d{9}$', 'Must be 233 followed by 9 digits, e.g. 233241234567']),
                _f('phone_display', 'Phone number as shown on the website', hint='e.g. +233 24 123 4567')]},
            {'name': 'delivery', 'label': 'Delivery zones and fees', 'file': 'content/settings/delivery.json', 'fields': [
                _f('zones', 'Delivery zones', 'list', label_singular='delivery zone', summary='{{fields.name}}', fields=[
                    _f('name', 'Zone name', hint='e.g. "Greater Accra & Tema". The fee is added to the label automatically.'),
                    _f('base_fee', 'Base fee (GHS)', 'number', value_type='float', min=0, default=0),
                    _f('per_kg', 'Fee per kg (GHS)', 'number', value_type='float', min=0, default=0),
                    _f('default', 'Selected by default', 'boolean', required=False, default=False)])]}]},
        {'name': 'pages', 'label': 'Page Texts', 'editor': {'preview': False},
         'description': 'Headings and paragraphs on each page. ' + FMT,
         'files': [{'name': name.replace('-', '_'), 'label': g['label'], 'file': f'content/pages/{name}.json',
                    'fields': [dict(_f(f['name'], f['label'], f['widget']), **({'hint': FMT} if f['widget'] == 'text' else {})) for f in g['fields']]}
                   for name, g in schema.items()]},
    ]
    return {
        'backend': _backend(),
        'publish_mode': 'editorial_workflow',
        'site_url': site_url, 'display_url': site_url,
        'media_folder': 'images/uploads', 'public_folder': '/images/uploads',
        'collections': collections,
    }

def write_admin(out, schema, preview, site_url):
    os.makedirs(f'{out}/admin', exist_ok=True)
    with open(f'{out}/admin/config.yml', 'w', encoding='utf-8') as f:
        f.write('# Generated by build/admin_config.py. Edit that file, not this one.\n')
        yaml.safe_dump(config(schema, site_url), f, sort_keys=False, allow_unicode=True, width=200)
    open(f'{out}/admin/index.html', 'w', encoding='utf-8').write(f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>Website Editor | Muhsineen Farms</title>
  <link rel="icon" type="image/png" href="/assets/img/favicon-32.png">
</head>
<body>
  <script src="https://unpkg.com/@sveltia/cms@{SVELTIA_VERSION}/dist/sveltia-cms.js" integrity="{SVELTIA_SRI}" crossorigin="anonymous"></script>
</body>
</html>
""")
