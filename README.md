# Muhsineen Farms Website

| Folder / file | What it is |
|---|---|
| `content/` | All editable content (products, vacancies, leaders, settings, page texts). Edited through the website editor. |
| `images/` | Photos. Staff uploads go to `images/uploads/`. |
| `site-source.html` | The design: layout, styles and site behaviour. Changed by a developer only. |
| `build/` | Scripts that combine the design and content into the finished website. |
| `wrangler.jsonc`, `package.json`, `package-lock.json`, `.python-version`, `build/requirements.txt` | Settings and pinned tool versions for automatic building and hosting on Cloudflare. |
| `docs/` | Guides: **SETUP-GUIDE.md** (one-time setup), **STAFF-GUIDE.md** (for editors), SEO and Supabase guides. |

**Staff:** see `docs/STAFF-GUIDE.md`. Edit content at `https://yoursite/admin/` (Sveltia CMS).

**First-time setup:** see `docs/SETUP-GUIDE.md`.

**Developers:** `pip install -r build/requirements.txt`, then `python3 build/build.py --preview` builds into `website/`.
On Cloudflare the domain comes from the `SITE_URL` build variable, and draft branches build as hidden previews. After changing the page design in
`site-source.html`, run `python3 build/extract_content.py` to refresh the editor's page-text fields
(needs Node.js; this resets `content/pages/` to the text currently in the design).
