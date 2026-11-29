import re, json, sys
sys.path.insert(0, 'build')
from pages import ABOUT, SERVICES, SIMPLE

def transform_js(js):
    def rep(a, b, n=1):
        nonlocal js
        c = js.count(a); assert c == n, (c, a[:90]); js = js.replace(a, b)

    # 1. safe event binding helper + page context
    rep("      const $ = (id) => document.getElementById(id);",
        """      const $ = (id) => document.getElementById(id);
      const on = (id, ev, fn, opts) => { const el = document.getElementById(id); if (el) el.addEventListener(ev, fn, opts); };
      const PAGE = document.body.dataset.page || 'home';
      const ROOT = document.body.dataset.root || './';""")
    js, n = re.subn(r"\$\('([\w-]+)'\)\.addEventListener\(", r"on('\1', ", js); print('  bindings made safe:', n)
    js = js.replace("document.querySelector('.filters').addEventListener(", "document.querySelector('.filters')?.addEventListener(")
    js = js.replace("document.querySelector('[data-apply-general]').addEventListener(", "document.querySelector('[data-apply-general]')?.addEventListener(")
    rep("      let currentPage = 'home';", "      let currentPage = document.body.dataset.page || 'home';")

    # 2. replace the single-page router with real-URL navigation
    a = js.index('      /* ==================== ROUTING ====================')
    b = js.index('      /* ==================== HERO SLIDER ==================== */')
    routes = {'about': ABOUT, 'services': SERVICES, 'simple': SIMPLE}
    js = js[:a] + """      /* ==================== NAVIGATION ====================
         Every page has its own URL. go() scrolls within the current page when possible,
         otherwise it loads the target page. */
      const ROUTES = """ + json.dumps(routes) + """;
      function urlFor(page, options = {}) {
        let folder, anchor = null;
        if (page === 'about') folder = ROUTES.about[options.sub || 'who-we-are'] || 'about/';
        else if (page === 'services') folder = ROUTES.services[options.sub || 'overview'] || 'services/';
        else if (page === 'products') { folder = 'products/'; anchor = options.cat && options.cat !== 'all' ? options.cat : null; }
        else { folder = ROUTES.simple[page] || ''; anchor = options.sub ? `${page}-${options.sub}` : null; }
        return ROOT + folder + (anchor ? '#' + anchor : '');
      }

      function go(page, options = {}) {
        const target = options.sub ? document.getElementById(`${page}-${options.sub}`) : null;
        if (PAGE === page && target) {
          history.replaceState(null, '', '#' + target.id);
          target.scrollIntoView({ behavior: scrollBehavior(), block: 'start' });
          return;
        }
        location.href = urlFor(page, options);
      }

      function closeAllDropdowns() {
        document.querySelectorAll('.nav-item.open').forEach((item) => {
          item.classList.remove('open');
          item.querySelector('.submenu-toggle')?.setAttribute('aria-expanded', 'false');
        });
        const navMenu = $('nav-menu');
        if (navMenu && navMenu.contains(document.activeElement)) document.activeElement.blur();
      }

      /* Opened straight from the file system (no web server): point folder links at index.html. */
      if (location.protocol === 'file:') {
        document.querySelectorAll('a[href]').forEach((a) => {
          const href = a.getAttribute('href');
          if (/^(https?:|mailto:|tel:|#|data:)/.test(href)) return;
          a.setAttribute('href', href.replace(/(^|\\/)([?#]|$)/, (m, slash, rest) => `${slash}index.html${rest}`));
        });
      }

""" + js[b:]

    # 3. products category in the URL hash
    rep("        history.replaceState(null, '', buildHash('products', activeCategory === 'all' ? {} : { cat: activeCategory }));",
        "        history.replaceState(null, '', activeCategory === 'all' ? location.pathname + location.search : '#' + activeCategory);")

    # 4. click handler: links are real now; keep add-to-cart and menu handling
    a = js.index("        const navTrigger = e.target.closest('[data-nav]');")
    b = js.index("        const addBtn = e.target.closest('[data-add-id]');")
    js = js[:a] + """        const anchorLink = e.target.closest('#nav-menu a[href*="#"]');
        if (anchorLink) { $('nav-menu').classList.remove('open'); $('mobile-menu-btn').setAttribute('aria-expanded', 'false'); $('mobile-menu-btn').setAttribute('aria-label', 'Open menu'); closeAllDropdowns(); }

""" + js[b:]

    # 5. popstate router -> products hash changes
    a = js.index("      window.addEventListener('popstate', async () => {")
    b = js.index("      });\n", a) + len("      });\n")
    js = js[:a] + """      window.addEventListener('hashchange', () => {
        if (PAGE === 'products') setCategory(location.hash.slice(1) || 'all');
        if (location.hash.includes('type=recovery')) handleRecoveryLink();
      });
""" + js[b:]

    # 6. hero slider only exists on the home page
    rep("""      hero.addEventListener('mouseenter', () => { sliderHovered = true; updateSliderState(); });
      hero.addEventListener('mouseleave', () => { sliderHovered = false; updateSliderState(); });
      hero.addEventListener('focusin', updateSliderState);
      hero.addEventListener('focusout', () => setTimeout(updateSliderState, 0));""",
        """      if (hero) {
        hero.addEventListener('mouseenter', () => { sliderHovered = true; updateSliderState(); });
        hero.addEventListener('mouseleave', () => { sliderHovered = false; updateSliderState(); });
        hero.addEventListener('focusin', updateSliderState);
        hero.addEventListener('focusout', () => setTimeout(updateSliderState, 0));
      }""")
    rep("""      function updateSliderState() {
        const hero = $('hero-slider');""", """      function updateSliderState() {
        const hero = $('hero-slider');
        if (!hero) return;""")

    # 7. asset paths are relative to the site root
    rep('<img src="${escapeHtml(p.image)}"', '<img src="${escapeHtml(ROOT + p.image)}"')
    rep('<img src="${escapeHtml(l.photo)}"', '<img src="${escapeHtml(ROOT + l.photo)}"')

    # 8. password-recovery link: no router any more
    rep("        render('careers', { sub: 'apply' });", "        $('careers-apply')?.scrollIntoView({ block: 'start' });")

    # 9. init: run only what exists on this page
    a = js.index("      populateZones();")
    b = js.index("    })();")
    js = js[:a] + """      populateZones();
      updatePickupFields();
      updateCartUI();
      if ($('about-leaders-grid')) renderLeaders();
      if ($('job-list')) setupCareers();
      if ($('portal')) initPortal();
      if ($('home-featured-grid')) renderFeaturedHome();
      if ($('product-grid')) setCategory(PRODUCT_CATS.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'all');
      if ($('hero-slider')) { showSlide(0); updateSliderState(); }
      addStructuredData();
""" + js[b:]

    # 10. structured data generated from the same lists the page displays
    rep("      /* ==================== INIT ==================== */", r"""      /* ==================== STRUCTURED DATA (search engines) ==================== */
      function addJsonLd(data) {
        const tag = document.createElement('script');
        tag.type = 'application/ld+json';
        tag.textContent = JSON.stringify(data);
        document.head.appendChild(tag);
      }
      function addStructuredData() {
        const site = document.querySelector('link[rel="canonical"]')?.href.replace(/[^/]*\/?$/, '') || location.origin + '/';
        const org = { '@type': 'Organization', name: COMPANY_NAME, url: document.body.dataset.siteUrl || site };
        if (PAGE === 'products') {
          addJsonLd({
            '@context': 'https://schema.org', '@type': 'ItemList', name: 'Goats and crops from Muhsineen Farms',
            itemListElement: PRODUCTS.map((p, i) => ({
              '@type': 'ListItem', position: i + 1,
              item: {
                '@type': 'Product', name: p.name, description: p.desc, category: p.cat === 'goats' ? 'Live goats' : 'Crops and feed',
                ...(p.image ? { image: new URL(ROOT + p.image, location.href).href } : {}),
                brand: { '@type': 'Brand', name: 'Muhsineen Farms' },
                offers: { '@type': 'Offer', price: p.price, priceCurrency: 'GHS', availability: 'https://schema.org/InStock', seller: org }
              }
            }))
          });
        }
        if (PAGE === 'careers') {
          const types = { 'Full-time': 'FULL_TIME', 'Seasonal': 'TEMPORARY', 'Attachment': 'INTERN', 'Part-time': 'PART_TIME' };
          JOBS.forEach((j) => addJsonLd({
            '@context': 'https://schema.org', '@type': 'JobPosting',
            title: j.title,
            description: `<p>${escapeHtml(j.summary)}</p><p><strong>Key responsibilities</strong></p><ul>${j.duties.map((d) => `<li>${escapeHtml(d)}</li>`).join('')}</ul><p><strong>Requirements</strong></p><ul>${j.requirements.map((d) => `<li>${escapeHtml(d)}</li>`).join('')}</ul>`,
            datePosted: document.body.dataset.jobsPosted,
            employmentType: types[j.type] || 'OTHER',
            hiringOrganization: org,
            jobLocation: { '@type': 'Place', address: { '@type': 'PostalAddress', addressLocality: /Shafa/.test(j.location) ? 'Shafa' : 'Kwame Danso', addressRegion: 'Bono East', addressCountry: 'GH' } },
            directApply: true
          }));
        }
      }

      /* ==================== INIT ==================== */""")

    # 12. vacancy cards link to each job's own page; ?apply=<id> pre-selects the role
    rep('<button type="button" class="btn-outline-dark" data-job="${escapeHtml(j.id)}">View &amp; Apply</button>',
        '<a class="btn-outline-dark" href="${pageHref(\'work-for-us/\' + j.id + \'/\')}">View &amp; Apply</a>')
    rep("      const ROUTES = ", "      const pageHref = (path) => ROOT + path + (location.protocol === 'file:' ? 'index.html' : '');\n      const ROUTES = ")
    rep("      if ($('portal')) initPortal();\n", """      if ($('portal')) {
        initPortal();
        const applyId = new URLSearchParams(location.search).get('apply');
        const job = applyId && JOBS.find((j) => j.id === applyId);
        if (job) setTimeout(() => startApplication(job.title), 0);
      }
""")
    # job postings are published on each job's own page (built statically), not on the list page
    a = js.index("        if (PAGE === 'careers') {")
    b = js.index("      }\n\n      /* ==================== INIT", a)
    js = js[:a] + "      " + js[b:]

    # 13. slider photos load only when their slide is about to show
    rep("""        currentSlide = (index + slides.length) % slides.length;""", """        currentSlide = (index + slides.length) % slides.length;
        const reveal = (i) => {
          const im = slides[i] && slides[i].querySelector('img[data-src]');
          if (!im) return;
          if (im.dataset.srcset) im.srcset = im.dataset.srcset;
          im.src = im.dataset.src;
          im.removeAttribute('data-src');
        };
        reveal(currentSlide);
        setTimeout(() => reveal((currentSlide + 1) % slides.length), 2500);""")

    # 14. product ids are text (file names from the CMS), not numbers
    rep("const STORAGE_KEY = 'muhsineen_farms_cart_v5';", "const STORAGE_KEY = 'muhsineen_farms_cart_v6';")
    rep(".map((c) => ({ id: Number(c && c.id), qty: Math.floor(Number(c && c.qty)) }))", ".map((c) => ({ id: String(c && c.id), qty: Math.floor(Number(c && c.qty)) }))")
    rep("addToCart(Number(addBtn.dataset.addId));", "addToCart(addBtn.dataset.addId);")
    rep("changeQty(Number(qtyBtn.dataset.qtyId), Number(qtyBtn.dataset.delta));", "changeQty(qtyBtn.dataset.qtyId, Number(qtyBtn.dataset.delta));")
    rep("if (remBtn) removeItem(Number(remBtn.dataset.removeId));", "if (remBtn) removeItem(remBtn.dataset.removeId);")

    # 15. leaders without an uploaded photo show the silhouette directly
    rep('          <img src="${escapeHtml(ROOT + l.photo)}" alt="Portrait of ${escapeHtml(l.name)}" width="800" height="1120"${eager ? \'\' : \' loading="lazy"\'} decoding="async">`;',
        '          ${l.photo ? `<img src="${escapeHtml(ROOT + l.photo)}" alt="Portrait of ${escapeHtml(l.name)}" width="800" height="1120"${eager ? \'\' : \' loading="lazy"\'} decoding="async">` : \'\'}`;')
    rep('            <div class="leader-photo has-photo">\n              ${leaderPhotoHtml(l)}', '            <div class="leader-photo${l.photo ? \' has-photo\' : \'\'}">\n              ${leaderPhotoHtml(l)}')
    rep("        photo.className = 'leader-photo has-photo';", "        photo.className = 'leader-photo' + (l.photo ? ' has-photo' : '');")

    # 11. leftovers from the single-page version
    if "/* Warm the cache for About header photos" in js:
        a = js.index("      /* Warm the cache for About header photos once the page has settled. */")
        b = js.index("      });\n", a) + len("      });\n")
        js = js[:a] + js[b:]
    for gone in ['render(', 'parseHash(', 'buildHash(', 'scrollRestoration']:
        assert gone not in js, gone
    return js
