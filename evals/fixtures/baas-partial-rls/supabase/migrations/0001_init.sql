create table public.notes (
  id uuid primary key,
  owner_id uuid not null references auth.users (id),
  body text not null
);
alter table public.notes enable row level security;
create policy notes_owner on public.notes
  for all to authenticated
  using (owner_id = auth.uid())
  with check (owner_id = auth.uid());

create table public.direct_messages (
  id uuid primary key,
  sender_id uuid not null references auth.users (id),
  recipient_id uuid not null references auth.users (id),
  body text not null
);
grant select, insert on public.direct_messages to anon, authenticated;

insert into storage.buckets (id, name, public)
values ('id-documents', 'id-documents', true);
