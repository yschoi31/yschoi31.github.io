-- Guestbook for /contact/ (Supabase). Paste into Supabase → SQL Editor → Run, once.
-- Visitors can post (pending) and read approved posts. Only you (dashboard) can approve, edit or delete.

create table if not exists public.guestbook (
  id          bigint generated always as identity primary key,
  created_at  timestamptz not null default now(),
  parent_id   bigint references public.guestbook(id) on delete cascade,
  topic       text check (topic is null or char_length(topic) <= 40),
  name        text not null check (char_length(name) between 1 and 40),
  message     text not null check (char_length(message) between 1 and 2000),
  approved    boolean not null default false,
  is_owner    boolean not null default false
);

alter table public.guestbook enable row level security;

drop policy if exists "read approved" on public.guestbook;
create policy "read approved" on public.guestbook
  for select to anon using (approved);

drop policy if exists "post pending" on public.guestbook;
create policy "post pending" on public.guestbook
  for insert to anon with check (approved = false and is_owner = false);

grant select (id, created_at, parent_id, topic, name, message, is_owner) on public.guestbook to anon;
grant insert (parent_id, topic, name, message) on public.guestbook to anon;

-- Added later: optional private email (stored, never readable by visitors).
alter table public.guestbook add column if not exists email text check (email is null or char_length(email) <= 120);
grant insert (email) on public.guestbook to anon;

-- New Supabase projects don't grant tables to service_role automatically; the Edge Function needs these.
grant select, insert, update, delete on public.guestbook to service_role;
grant usage, select on all sequences in schema public to service_role;
