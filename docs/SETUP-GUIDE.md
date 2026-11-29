# One-Time Setup: Publishing and the Website Editor

This is done **once**, by whoever manages the website (about one hour). Afterwards, staff edit the website in their
browser using the [Staff Guide](STAFF-GUIDE.md), and nothing here needs repeating.

**How it fits together**

| Service | What it does | Cost |
|---|---|---|
| **GitHub** | Stores the website files and keeps a full history of every change | Free |
| **Cloudflare Workers** | Builds and hosts the website, rebuilding automatically after every published change | Free plan is enough |
| **Sveltia CMS** | The editor at `yoursite/admin/`, where staff change content with simple forms | Free, open source |
| **Sveltia CMS Authenticator** | A small Cloudflare script that lets staff sign in to the editor with GitHub | Free plan is enough |

---

## Step 1: Create the GitHub repository

1. Create a GitHub account for the company at **github.com** (use a shared company email, for example `web@…`).
2. Recommended: create an **organisation** (for example `muhsineen-farms`) so the website doesn't belong to one person.
3. Create a new repository named `website`, set to **Private**, without a README.
4. Install **GitHub Desktop** (desktop.github.com) and sign in with the company account.
5. In GitHub Desktop: **File → Clone repository**, choose `website`, and pick a folder on your computer.
6. Copy **everything inside this project folder** into the cloned folder: `build`, `content`, `docs`, `images`,
   `site-source.html`, `wrangler.jsonc`, `package.json`, `package-lock.json`, `.python-version`, `.gitignore` and `README.md`.
   On Windows, turn on *View → Show → Hidden items* so the files starting with a dot are copied too.
7. In GitHub Desktop, type the summary "Initial website", click **Commit to main**, then **Push origin**.

Write down the repository name in the form `owner/website` (for example `muhsineen-farms/website`). It's needed below.

## Step 2: Publish with Cloudflare

1. Create an account at **dash.cloudflare.com**.
2. Go to **Workers & Pages → Create → Import a repository**, connect your GitHub account, and choose the `website` repository.
3. Set the project name to exactly **`muhsineen-farms`** (it must match the name in `wrangler.jsonc`).
4. Leave the build command **empty** and keep the deploy command **`npx wrangler deploy`**. The build runs automatically,
   because it is set in `wrangler.jsonc`, and the deploy tool's version is fixed by `package-lock.json`.
5. Under **Build variables and secrets**, add:

   | Variable | Value |
   |---|---|
   | `SITE_URL` | Your website address, e.g. `https://www.muhsineenfarms.com` (no slash at the end). Until your domain is connected, use the `…workers.dev` address Cloudflare gives you. |
   | `CMS_REPO` | Your repository, e.g. `muhsineen-farms/website` |

6. Click **Deploy**. After 2–4 minutes the site is live at an address like `https://muhsineen-farms.<your-account>.workers.dev`.

If `SITE_URL` is missing, the site still builds but tells search engines not to list it (a safety measure). The build log
says so.

## Step 3: Connect your own domain (e.g. muhsineenfarms.com)

1. In Cloudflare, **add your domain** (*Websites → Add a site*) and change the nameservers at your domain registrar to the two
   Cloudflare gives you. This can take a few hours.
2. Open the `muhsineen-farms` Worker → **Settings → Domains & Routes → Add → Custom domain**, and enter `www.muhsineenfarms.com`
   (add the bare `muhsineenfarms.com` too if you like). HTTPS is automatic.
3. Change the `SITE_URL` build variable to `https://www.muhsineenfarms.com`, then run a new build
   (**Deployments → … → Retry build**, or publish any change).

## Step 4: Turn on editor sign-in

Staff sign in with GitHub. GitHub needs a small "authenticator" script to complete the sign-in, which you install once.

1. Go to **github.com/sveltia/sveltia-cms-auth** and click **Deploy to Cloudflare Workers**. Follow the prompts.
   When it's done, copy the Worker's address, e.g. `https://sveltia-cms-auth.<your-account>.workers.dev`.
2. In GitHub (company account): **Settings → Developer settings → OAuth Apps → New OAuth App**:
   - Application name: `Muhsineen Farms Website Editor`
   - Homepage URL: your website address
   - Authorization callback URL: **the Worker address from step 1 followed by `/callback`**
   Click **Register application**, then **Generate a new client secret**. Keep this page open.
3. In Cloudflare, open the `sveltia-cms-auth` Worker → **Settings → Variables and Secrets**, and add:
   - `GITHUB_CLIENT_ID`: the Client ID from GitHub
   - `GITHUB_CLIENT_SECRET`: the Client Secret from GitHub (choose type **Secret**)
   - `ALLOWED_DOMAINS`: your site's hostnames, e.g. `www.muhsineenfarms.com, muhsineen-farms.<your-account>.workers.dev`
   Click **Deploy**.
4. Back on the `muhsineen-farms` Worker, add a third build variable **`CMS_AUTH_URL`** with the authenticator's address
   (from step 1, without `/callback`), then run a new build.
5. Open `https://yoursite/admin/`, click **Sign In with GitHub**, and approve the request. You should see the editor.

## Step 5: Give staff access

1. Each editor creates a free account at **github.com**.
2. In the repository: **Settings → Collaborators → Add people**, enter their GitHub username, choose **Write** access.
3. They accept the email invitation, then sign in at `yoursite/admin/`.
4. Send them the **Staff Guide**.

To remove someone (for example when they leave), delete them from **Collaborators**. Access stops immediately.

## Step 6: Before launch

- In the editor, check **Contact & Delivery → Contact details** has the real WhatsApp number.
- Replace the draft **Vacancies**, crop **prices**, and the **Page Texts** listed in the project notes.
- Complete the yellow [placeholders] in **Page Texts → Privacy Policy** and **Terms of Use**.
- Follow `SEO-AND-SHARING.md` to submit the site to Google.

---

## Good to know

- **Approvals.** Every change is saved as a draft (on its own branch in GitHub) and only goes live when someone publishes it.
  Changes move through *Draft → In Review → Ready*. Agree internally who publishes, for example staff send changes for review
  and a manager publishes.
- **Draft previews: turn them off.** Every saved draft lives on its own branch in GitHub. Cloudflare can build those branches
  as previews, but the approval workflow doesn't need them, and Cloudflare's newest preview command is still in beta.
  Open the Worker → **Settings → Build** and turn off builds for **non-production branches**. If you later want previews,
  turn them back on and set the non-production (preview) command to **`npx wrangler versions upload`**; previews are
  automatically hidden from search engines.
- **Undo.** Cloudflare keeps every published version: open the Worker → **Deployments**, and roll back to an earlier one.
  To also reverse the change in the content, open GitHub Desktop → **History**, right-click the change →
  **Revert changes in commit**, then **Push origin**.
- **Failed builds.** If a change would break the site, the build stops and the current version stays online.
  The reason is shown in the Worker's **Deployments** build log.
- **Editor version.** The editor is pinned to Sveltia CMS 0.266.0 (`SVELTIA_VERSION` in `build/admin_config.py`), with an
  integrity hash (`SVELTIA_SRI`) so the browser refuses any altered copy. Sveltia released version 5.0 on 26 November 2026.
  Upgrade deliberately once it has settled: change both values (the new hash can be generated at srihash.org from the
  file address `https://unpkg.com/@sveltia/cms@VERSION/dist/sveltia-cms.js`), then test signing in and publishing.
- **Build allowance.** A full build takes well under a minute of work plus Cloudflare's setup time. The Workers free plan
  includes 3,000 build minutes a month with one build at a time, which covers well over a thousand published changes a month.
  If several changes are published together, they queue and go live one after another.
- **Design changes** (layout, new sections) are made in `site-source.html` by a developer. After a design change,
  run `python3 build/extract_content.py` so the editor's page-text fields match the new design.
- **Candidate portal (Supabase).** The `SUPABASE_URL` and `SUPABASE_ANON_KEY` settings are in `site-source.html`
  (search for them). See `SUPABASE-SETUP.md`.
