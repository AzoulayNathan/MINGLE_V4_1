-- DRAFT: foundational schema for the future Supabase deployment.
-- Apply only to a disposable development project after review. Not a complete production migration.
begin;
create extension if not exists pgcrypto;
create table public.profiles(id uuid primary key references auth.users(id) on delete cascade, first_name text not null, city text, birth_date date, interests text[] not null default '{}', preferences jsonb not null default '{}', visible boolean not null default false, created_at timestamptz not null default now());
create table public.cities(id uuid primary key default gen_random_uuid(), slug text unique not null, name text not null, timezone text not null default 'Europe/Paris');
create table public.categories(id uuid primary key default gen_random_uuid(), slug text unique not null, name text not null, pillar text not null);
create table public.events(id uuid primary key default gen_random_uuid(), slug text unique not null, title text not null, description text not null default '', city_id uuid not null references public.cities, category_id uuid not null references public.categories, start_at timestamptz not null, end_at timestamptz not null, capacity integer not null check(capacity>0), status text not null default 'draft' check(status in ('draft','scheduled','published','closed','cancelled','archived')), location_public text, media jsonb not null default '[]', programme jsonb not null default '[]', check(end_at>start_at));
create table public.ticket_types(id uuid primary key default gen_random_uuid(), event_id uuid not null references public.events, name text not null, price_minor integer not null check(price_minor>=0), currency char(3) not null default 'EUR', quota integer not null check(quota>0), sales_start timestamptz, sales_end timestamptz, unique(id,event_id), check(sales_end is null or sales_start is null or sales_end>sales_start));
create table public.orders(id uuid primary key default gen_random_uuid(), user_id uuid not null references public.profiles, event_id uuid not null references public.events, request_key text not null, status text not null default 'pending' check(status in ('pending','paid','expired','failed','partial_refund','refunded','disputed')), total_minor integer not null check(total_minor>=0), currency char(3) not null, hold_expires_at timestamptz, stripe_session_id text unique, created_at timestamptz not null default now(), unique(user_id,request_key),unique(id,event_id));
create table public.order_items(id uuid primary key default gen_random_uuid(), order_id uuid not null, event_id uuid not null, ticket_type_id uuid not null, quantity integer not null check(quantity between 1 and 6), unit_minor integer not null check(unit_minor>=0), foreign key(order_id,event_id) references public.orders(id,event_id),foreign key(ticket_type_id,event_id) references public.ticket_types(id,event_id));
create table public.tickets(id uuid primary key default gen_random_uuid(), order_id uuid not null, event_id uuid not null, token_hash text unique not null, participant_name text not null, status text not null default 'valid' check(status in ('valid','checked','void')), checked_at timestamptz, foreign key(order_id,event_id) references public.orders(id,event_id));
create table public.favorites(user_id uuid not null references public.profiles on delete cascade,event_id uuid not null references public.events on delete cascade, primary key(user_id,event_id));
create table public.staff_assignments(user_id uuid not null references public.profiles on delete cascade,event_id uuid not null references public.events on delete cascade, role text not null check(role in ('organizer','staff')), primary key(user_id,event_id));
create table public.consents(id uuid primary key default gen_random_uuid(), user_id uuid not null references public.profiles on delete cascade, purpose text not null, version text not null, granted boolean not null, recorded_at timestamptz not null default now());
create table public.payment_events(provider_event_id text primary key, received_at timestamptz not null default now(), processed_at timestamptz, status text not null default 'received');
create table public.outbox(id uuid primary key default gen_random_uuid(), event_key text unique not null, kind text not null, payload jsonb not null default '{}', state text not null default 'pending', attempts integer not null default 0, available_at timestamptz not null default now());
create table public.audit_log(id bigint generated always as identity primary key, actor uuid, action text not null, object_id text not null, created_at timestamptz not null default now());
create table public.connections(id uuid primary key default gen_random_uuid(), requester uuid not null references public.profiles on delete cascade, recipient uuid not null references public.profiles on delete cascade, kind text not null check(kind in ('friendship','dating')), status text not null check(status in ('pending','accepted','declined','removed')), check(requester<>recipient),unique(requester,recipient,kind));
create table public.blocks(blocker uuid not null references public.profiles on delete cascade, blocked uuid not null references public.profiles on delete cascade, primary key(blocker,blocked),check(blocker<>blocked));
create index orders_event_status_idx on public.orders(event_id,status,hold_expires_at);
create index events_public_idx on public.events(status,start_at);
create index tickets_event_idx on public.tickets(event_id,status);
-- Deny by default. Expose only safe public columns; no service role key in client.
do $$ declare t text; begin foreach t in array array['profiles','cities','categories','events','ticket_types','orders','order_items','tickets','favorites','staff_assignments','consents','payment_events','outbox','audit_log','connections','blocks'] loop execute format('alter table public.%I enable row level security',t);execute format('revoke all on public.%I from anon, authenticated',t);end loop; end $$;
grant select on public.cities,public.categories to anon,authenticated;
create policy city_read on public.cities for select using(true);
create policy category_read on public.categories for select using(true);
grant select on public.events,public.ticket_types to anon,authenticated;
create policy event_read on public.events for select using(status='published' and start_at>now());
create policy ticket_type_read on public.ticket_types for select using(exists(select 1 from public.events e where e.id=event_id and e.status='published' and e.start_at>now()));
grant select on public.profiles,public.orders,public.order_items,public.favorites to authenticated;
create policy own_profile on public.profiles for select using(auth.uid()=id);
create policy own_order on public.orders for select using(auth.uid()=user_id);
create policy own_order_items on public.order_items for select using(exists(select 1 from public.orders o where o.id=order_id and o.user_id=auth.uid()));
create policy own_favorites on public.favorites for select using(auth.uid()=user_id);
-- No direct client writes and no direct ticket token_hash reads. Implement versioned server commands with role checks.
-- Remaining: atomic checkout RPC with event row lock + quota + expiry, payment reconciliation,
-- refund accounting, assignments, GDPR, notification worker and admin access. See PROMPT_CURSOR.md.
commit;
