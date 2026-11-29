# Page catalogue: URL, metadata and which part of the source each page shows.
PLACEHOLDER_URL = 'https://www.muhsineenfarms.com'
SITE_URL = PLACEHOLDER_URL   # <-- set your real domain here, then rebuild (python3 build/build.py)
SITE_NAME = 'Muhsineen Farms'

ABOUT = {  # slug in source -> folder
 'who-we-are': 'about/', 'our-leaders': 'about/leadership/', 'our-people': 'about/our-people/',
 'shariah-ethics-committee': 'about/shariah-ethics-committee/', 'corporate-governance': 'about/corporate-governance/',
 'our-milestone': 'about/milestones/'}
SERVICES = {
 'overview': 'services/', 'advisory': 'services/agribusiness-advisory/', 'training': 'services/agribusiness-training/',
 'research': 'services/research-innovation/', 'halal-ethical': 'services/halal-ethical-farming/',
 'farm-management': 'services/farm-management-solution/'}
SIMPLE = {'home': '', 'products': 'products/', 'sustainability': 'sustainability/', 'careers': 'work-for-us/',
          'privacy': 'privacy-policy/', 'terms': 'terms-of-use/'}

def url_for(page, sub=None, cat=None):
    """Return (folder, anchor) for a link target from the original single-page app."""
    if page == 'about':
        return ABOUT.get(sub or 'who-we-are', 'about/'), None
    if page == 'services':
        return SERVICES.get(sub or 'overview', 'services/'), None
    if page == 'products':
        return 'products/', (cat if cat and cat != 'all' else None)
    folder = SIMPLE.get(page, '')
    anchor = f'{page}-{sub}' if sub else None
    return folder, anchor

PAGES = [
 dict(key='home', src='home', path='', title="Muhsineen Farms | Goats, Crops & Agribusiness in Ghana",
      desc="Shari'ah-compliant goat farming, crops and agribusiness services from Shafa and Kwame Danso, Bono East, Ghana. Order goats and crops on WhatsApp.",
      og_bg='images/hero-goats.jpg', og_kicker='Goats · Crops · Agribusiness Services', og_title='Sustainably Grown. Locally Raised.', crumbs=[]),
 dict(key='about', src=('about','who-we-are'), path='about/', title="About Us | Muhsineen Farms",
      desc="Muhsineen Farms Ltd is an ethical, Shari'ah-compliant agribusiness with its farm in Shafa and corporate office in Kwame Danso, Bono East, Ghana.",
      og_bg='images/who.jpg', og_kicker='About Us', og_title='Ethical Agriculture Rooted in Bono East', crumbs=[('About Us', None)]),
 dict(key='leadership', src=('about','our-leaders'), path='about/leadership/', title="Our Leaders | Muhsineen Farms",
      desc="Meet the leadership team guiding Muhsineen Farms Ltd's farm operations, smallholder partnerships, finance and Shari'ah-compliant governance.",
      og_bg='images/leaders.jpg', og_kicker='About Us', og_title='Our Leaders', crumbs=[('About Us','about/'),('Our Leaders',None)]),
 dict(key='people', src=('about','our-people'), path='about/our-people/', title="Our People | Muhsineen Farms",
      desc="The farm stewards, field officers and support staff behind Muhsineen Farms' goat and crop production in Shafa, Bono East.",
      og_bg='images/people.jpg', og_kicker='About Us', og_title='The Team Behind Every Harvest', crumbs=[('About Us','about/'),('Our People',None)]),
 dict(key='shariah', src=('about','shariah-ethics-committee'), path='about/shariah-ethics-committee/', title="Shari'ah & Ethics Committee | Muhsineen Farms",
      desc="How our independent Shari'ah & Ethics Committee oversees contracts, sourcing, animal welfare and fair dealing at Muhsineen Farms.",
      og_bg='images/shariah.jpg', og_kicker='About Us', og_title="Shari'ah & Ethics Committee", crumbs=[('About Us','about/'),("Shari'ah & Ethics Committee",None)]),
 dict(key='governance', src=('about','corporate-governance'), path='about/corporate-governance/', title="Corporate Governance | Muhsineen Farms",
      desc="Statutory compliance, Takaful risk management and accountability at Muhsineen Farms Ltd, a company incorporated in Ghana.",
      og_bg='images/gov.jpg', og_kicker='About Us', og_title='Corporate Governance', crumbs=[('About Us','about/'),('Corporate Governance',None)]),
 dict(key='milestones', src=('about','our-milestone'), path='about/milestones/', title="Our Milestones | Muhsineen Farms",
      desc="From starting farm operations in Shafa in 2024 and incorporation in June 2026 to planned Halal processing and AfCFTA export.",
      og_bg='images/mile.jpg', og_kicker='About Us', og_title='From Shafa to West Africa', crumbs=[('About Us','about/'),('Our Milestones',None)]),
 dict(key='services', src=('services','overview'), path='services/', title="Agribusiness Services in Ghana | Muhsineen Farms",
      desc="Agribusiness advisory, training, research, Halal and ethical farming, and farm management with ERP software, from our farm in Bono East, Ghana.",
      og_bg='images/services.jpg', og_kicker='Services', og_title='Agricultural Expertise, Proven on Our Own Farm', crumbs=[('Services',None)]),
 dict(key='advisory', src=('services','advisory'), path='services/agribusiness-advisory/', title="Agribusiness Advisory | Muhsineen Farms",
      desc="Feasibility studies, business plans, enterprise design and market strategy for agricultural ventures in Ghana's middle belt.",
      og_bg='images/what.jpg', og_kicker='Services', og_title='Agribusiness Advisory', crumbs=[('Services','services/'),('Agribusiness Advisory',None)]),
 dict(key='training', src=('services','training'), path='services/agribusiness-training/', title="Agribusiness Training | Muhsineen Farms",
      desc="Hands-on courses in goat husbandry, feed formulation and climate-smart agronomy, taught on our working farm in Shafa, Bono East.",
      og_bg='images/people.jpg', og_kicker='Services', og_title='Agribusiness Training', crumbs=[('Services','services/'),('Agribusiness Training',None)]),
 dict(key='research', src=('services','research'), path='services/research-innovation/', title="Research & Innovation | Muhsineen Farms",
      desc="On-farm trials in goat breeding, forage, low-cost feed and soil fertility, with research partners in Ghana.",
      og_bg='images/mile.jpg', og_kicker='Services', og_title='Research & Innovation', crumbs=[('Services','services/'),('Research & Innovation',None)]),
 dict(key='halal', src=('services','halal-ethical'), path='services/halal-ethical-farming/', title="Halal & Ethical Farming | Muhsineen Farms",
      desc="Guidance on Halal husbandry, animal welfare, Shari'ah-reviewed contracts and traceable, ethical livestock supply chains in Ghana.",
      og_bg='images/products.jpg', og_kicker='Services', og_title='Halal & Ethical Farming', crumbs=[('Services','services/'),('Halal & Ethical Farming',None)]),
 dict(key='farm-management', src=('services','farm-management'), path='services/farm-management-solution/', title="Farm Management & ERP Software | Muhsineen Farms",
      desc="Professional farm management for owners and investors, powered by our Farm Management ERP for herd, crop, stock and finance records.",
      og_bg='images/leaders.jpg', og_kicker='Services', og_title='Farm Management Solution', crumbs=[('Services','services/'),('Farm Management Solution',None)]),
 dict(key='products', src='products', path='products/', title="Buy Goats & Crops in Ghana | Muhsineen Farms",
      desc="Order West African Dwarf and Boer-cross goats, maize, soybeans, cowpea and goat feed from our farm in Shafa, Bono East, with delivery across Ghana.",
      og_bg='images/hero-crops.jpg', og_kicker='Products', og_title='Quality Goats & Farm-Grown Crops', crumbs=[('Products',None)]),
 dict(key='sustainability', src='sustainability', path='sustainability/', title="Sustainability | Muhsineen Farms",
      desc="Our People, Planet and Prosperity framework, 2030 targets and long-term ambition for regenerative, climate-resilient farming in Bono East.",
      og_bg='images/sust.jpg', og_kicker='Sustainability', og_title='Farming That Gives Back More Than It Takes', crumbs=[('Sustainability',None)]),
 dict(key='careers', src='careers', path='work-for-us/', title="Careers & Vacancies | Muhsineen Farms",
      desc="Jobs, National Service and attachments at our farm in Shafa and office in Kwame Danso. View current vacancies and apply online.",
      og_bg='images/careers.jpg', og_kicker='Work for Us', og_title='Grow Your Career With Muhsineen Farms', crumbs=[('Work for Us',None)]),
 dict(key='privacy', src='privacy', path='privacy-policy/', title="Privacy Policy | Muhsineen Farms",
      desc="How Muhsineen Farms Ltd collects, uses and protects your personal data under Ghana's Data Protection Act, 2012 (Act 843).",
      og_bg=None, og_kicker='Legal', og_title='Privacy Policy', crumbs=[('Privacy Policy',None)]),
 dict(key='terms', src='terms', path='terms-of-use/', title="Terms of Use | Muhsineen Farms",
      desc="The terms that apply to using our website, ordering goats and crops, and applying for jobs with Muhsineen Farms Ltd.",
      og_bg=None, og_kicker='Legal', og_title='Terms of Use', crumbs=[('Terms of Use',None)]),
]
