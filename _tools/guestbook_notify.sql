-- Email notifications for the guestbook. Run once in Supabase -> SQL Editor,
-- AFTER deploying the Edge Function "guestbook-admin" (_tools/guestbook-admin/index.ts).

-- Private email column (if not added yet) and a flag so each row is emailed only once.
alter table public.guestbook add column if not exists email text check (email is null or char_length(email) <= 120);
grant insert (email) on public.guestbook to anon;
alter table public.guestbook add column if not exists notified boolean not null default false;

create extension if not exists pg_net with schema extensions;

create or replace function public.guestbook_notify() returns trigger
language plpgsql security definer set search_path = public, extensions as $$
begin
  perform net.http_post(
    url     := 'https://zwyychnkvpgyjhsoamse.supabase.co/functions/v1/guestbook-admin',
    body    := jsonb_build_object('action', 'notify', 'id', new.id),
    headers := '{"Content-Type": "application/json"}'::jsonb
  );
  return new;
end $$;

drop trigger if exists guestbook_notify on public.guestbook;
create trigger guestbook_notify after insert on public.guestbook
  for each row when (not new.is_owner) execute function public.guestbook_notify();
