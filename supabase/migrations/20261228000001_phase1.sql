-- Labels and times only. No column here can hold a coordinate.
create table public.status (
  id boolean primary key default true check (id),
  label text check (label in ('at_ah8', 'on_campus', 'at_home', 'off_campus', 'out_of_range')),
  distance_km real,
  since timestamptz,
  seen_at timestamptz,
  evidence_at timestamptz,
  outside_since timestamptz,
  crossed_zone text check (crossed_zone in ('ah8', 'home')),
  crossed_event text check (crossed_event in ('enter', 'leave')),
  crossed_at timestamptz,
  ghost boolean not null default false,
  version integer not null default 0,
  received_at timestamptz,
  constraint distance_only_off_campus
    check (distance_km is null or (label is not null and label = 'off_campus'))
);
insert into public.status default values;

-- Public zones only. Home visits are never recorded.
create table public.visits (
  id bigint generated always as identity primary key,
  zone_id text not null check (zone_id = 'ah8'),
  entered_at timestamptz not null,
  left_at timestamptz check (left_at >= entered_at)
);
create unique index one_open_visit on public.visits (zone_id) where left_at is null;

alter table public.status enable row level security;
alter table public.visits enable row level security;
revoke all on public.status, public.visits from public, anon, authenticated;
grant select, insert, update, delete on public.status, public.visits to service_role;

-- Saves one report. Returns false if another report was saved first, so the caller can redo its sums.
create function public.apply_report(expected_version integer, s jsonb, visit_entered bigint, visit_left bigint)
returns boolean language plpgsql set search_path = '' as $$
begin
  update public.status set
    label = s->>'label',
    distance_km = (s->>'distanceKm')::real,
    since = to_timestamp((s->>'since')::bigint),
    seen_at = to_timestamp((s->>'seenAt')::bigint),
    evidence_at = to_timestamp((s->>'evidenceAt')::bigint),
    outside_since = to_timestamp((s->>'outsideSince')::bigint),
    crossed_zone = s->>'crossedZone',
    crossed_event = s->>'crossedEvent',
    crossed_at = to_timestamp((s->>'crossedAt')::bigint),
    version = version + 1,
    received_at = now()
  where version = expected_version and not ghost;
  if not found then return false; end if;

  if visit_left is not null then
    update public.visits set left_at = to_timestamp(visit_left) where zone_id = 'ah8' and left_at is null;
  end if;
  if visit_entered is not null then
    insert into public.visits (zone_id, entered_at) values ('ah8', to_timestamp(visit_entered));
  end if;
  return true;
end $$;
revoke all on function public.apply_report(integer, jsonb, bigint, bigint) from public, anon, authenticated;
grant execute on function public.apply_report(integer, jsonb, bigint, bigint) to service_role;
