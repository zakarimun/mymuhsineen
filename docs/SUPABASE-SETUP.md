# Candidate Portal: Supabase Setup

The **Work for Us > Apply Online** portal lets candidates create an account, apply with a CV and track their applications.
Until you complete these steps, it runs in **demo mode**: accounts live only in the visitor's browser and each
application is handed to WhatsApp. Connecting Supabase (free tier is enough to start) gives you real accounts,
a database of applications and secure CV storage.

Allow about 20 minutes.

---

## 1. Create the project

1. Go to <https://supabase.com>, sign up and click **New project**.
2. Name it `muhsineen-careers`, set a strong database password and choose the region closest to Ghana (e.g. Europe West).

## 2. Configure sign-in

In **Authentication > Sign In / Providers**:

- Make sure **Email** is enabled.
- Keep **Confirm email** switched **on** (recommended). Candidates then confirm their address before logging in.

In **Authentication > URL Configuration**:

- **Site URL**: your website address, e.g. `https://www.muhsineenfarms.com`
- **Redirect URLs**: add the same address followed by `/**` (password-reset links return to `/work-for-us/`)

These make the "confirm email" and "reset password" links return to your site.

## 3. Create the tables and storage

Open **SQL Editor > New query**, paste everything below and click **Run**.

```sql
-- Candidate profiles (one per account)
create table public.profiles (
  id            uuid primary key references auth.users on delete cascade,
  full_name     text,
  phone         text,
  town          text,
  qualification text,
  experience    text,
  updated_at    timestamptz default now()
);
alter table public.profiles enable row level security;
create policy "Candidates read own profile"   on public.profiles for select using (auth.uid() = id);
create policy "Candidates create own profile" on public.profiles for insert with check (auth.uid() = id);
create policy "Candidates update own profile" on public.profiles for update using (auth.uid() = id);

-- Job applications
create table public.applications (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null default auth.uid() references auth.users on delete cascade,
  reference     text not null,
  position      text not null,
  full_name     text,
  email         text,
  phone         text,
  town          text,
  qualification text,
  experience    text,
  message       text,
  cv_path       text,
  status        text not null default 'Submitted'
                check (status in ('Submitted','Under review','Shortlisted','Interview','Offered','Hired','Not selected','Closed')),
  created_at    timestamptz default now()
);
alter table public.applications enable row level security;
create policy "Candidates read own applications" on public.applications
  for select using (auth.uid() = user_id);
create policy "Candidates submit applications" on public.applications
  for insert with check (auth.uid() = user_id and status = 'Submitted');
-- No update/delete policy: only your team (via the dashboard) can change status.

-- Private bucket for CVs; each candidate can only use their own folder
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('cvs', 'cvs', false, 5242880,
        array['application/pdf','application/msword',
              'application/vnd.openxmlformats-officedocument.wordprocessingml.document']);

create policy "Candidates upload own CV" on storage.objects
  for insert to authenticated
  with check (bucket_id = 'cvs' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "Candidates read own CV" on storage.objects
  for select to authenticated
  using (bucket_id = 'cvs' and (storage.foldername(name))[1] = auth.uid()::text);
```

## 4. Connect the website

1. In Supabase open **Project Settings > API**.
2. Copy the **Project URL** and the **anon public** key.
3. Open `site-source.html`, find these lines near the top of the script, paste the values, and publish the change (commit and push):

```js
const SUPABASE_URL = 'https://YOUR-PROJECT.supabase.co';
const SUPABASE_ANON_KEY = 'eyJhbGciOi...';
```

4. Cloudflare rebuilds the site. The yellow "Demo mode" note disappears and accounts become real.

> The **anon** key is designed to be public; the security rules above protect each candidate's data.
> **Never** put the `service_role` key in the website.

## 5. Managing applications

- **See applications:** Supabase > **Table Editor > applications**. Sort by `created_at`.
- **Update progress:** edit the `status` cell (Submitted, Under review, Shortlisted, Interview, Offered, Hired, Not selected, Closed).
  Candidates see the new status under **My Applications** next time they log in.
- **Download a CV:** **Storage > cvs**, open the folder named with the candidate's ID (the `user_id` column), then download.
  The file path is also in the `cv_path` column.
- **Candidate details:** **Table Editor > profiles**, or **Authentication > Users** for email addresses.
- **Email alerts (optional):** **Database > Webhooks** can call an email service whenever a row is added to `applications`.

## 6. Editing vacancies

Vacancies are managed in the website editor (**Vacancies**). Candidates choose from the same list when applying.
