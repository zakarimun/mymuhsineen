# Search & Sharing Guide

Your website is now a proper multi-page site. Every page has its own web address, title, description,
sharing image and structured data, so search engines can list each page and links look good when shared.

## What is in the `website` folder

| Address | Page |
|---|---|
| `/` | Home |
| `/about/`, `/about/leadership/`, `/about/our-people/`, `/about/shariah-ethics-committee/`, `/about/corporate-governance/`, `/about/milestones/` | About Us |
| `/services/` and five service pages, e.g. `/services/agribusiness-training/` | Services |
| `/products/` (filters: `/products/#goats`, `/products/#crops`) | Products |
| `/work-for-us/` and one page per vacancy, e.g. `/work-for-us/farm-manager/` | Careers |
| `/sustainability/`, `/privacy-policy/`, `/terms-of-use/` | Other pages |
| `sitemap.xml`, `robots.txt`, `404.html` | For search engines and missing pages |

Old links from the previous version (for example `/#services-training`) automatically redirect to the new pages.

## 1. Your domain

The website's address comes from the `SITE_URL` build variable in Cloudflare (see `SETUP-GUIDE.md`, steps 2 and 3).
It's used for every page, the sitemap and the sharing previews. After connecting your own domain, update `SITE_URL`
and run a new build. If `SITE_URL` is missing, and for draft previews, the site is automatically hidden from search engines.

## 2. Publish

Publishing is automatic through Cloudflare. See `SETUP-GUIDE.md`.

## 3. Tell Google about the site

1. Go to **Google Search Console** (search.google.com/search-console) and add your domain.
2. Verify ownership (Search Console gives you a DNS record to add at your domain registrar).
3. Under **Sitemaps**, submit `sitemap.xml`.
4. Use **URL Inspection** on the home page and click *Request indexing*.

Do the same in **Bing Webmaster Tools** (it can import your Search Console settings in one click).

## 4. Create a Google Business Profile (most important for local customers)

People searching "goats for sale Kwame Danso" or "farm Bono East" mostly see the **map results**, which come from
Google Business Profile, not from websites. At business.google.com:

- Business name: Muhsineen Farms Ltd; category such as *Farm* or *Livestock producer*.
- Add the Kwame Danso office address and the Shafa farm location, phone/WhatsApp number and opening hours.
- Add your website address and real photos of the farm, goats and team.
- Use exactly the same name, address and phone number everywhere (website, Google, Facebook).

## 5. Check the results

- **Sharing previews:** Facebook Sharing Debugger (developers.facebook.com/tools/debug). Paste a page address and click *Scrape Again* after changes.
- **Structured data:** Google Rich Results Test (search.google.com/test/rich-results). Test `/work-for-us/` (job postings) and `/products/` (products).
- **Speed and quality:** PageSpeed Insights (pagespeed.web.dev).

## 6. Job postings in Google search

Each vacancy has its own page with the full description and Google's job-posting markup, as Google requires
(job markup must be on the individual job page, not on a list of jobs). Because this is real information about
your company, **replace the draft vacancies with real ones before launch**. Vacancies are edited in the website editor
(**Vacancies**). Tick **Position filled** as soon as a job is filled.

## 7. Keep it fresh

Search engines favour sites that are updated. Adding real farm photos, updating products and prices,
and posting real vacancies all help. When content changes significantly, resubmit `sitemap.xml` in Search Console.
