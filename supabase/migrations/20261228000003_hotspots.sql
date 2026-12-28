-- Which public place he is at, by name only. Only meaningful on campus.
alter table public.status add column hotspot text check (hotspot ~ '^[a-z]{2,20}$');
alter table public.status add constraint hotspot_only_on_campus
  check (hotspot is null or (label is not null and label = 'on_campus'));
alter table public.status drop constraint status_crossed_zone_check;
alter table public.status add constraint status_crossed_zone_check check (crossed_zone ~ '^[a-z0-9]{2,20}$');

create or replace function public.apply_report(expected_version integer, s jsonb, visit_entered bigint, visit_left bigint)
returns boolean language plpgsql set search_path = '' as $$
begin
  update public.status set
    label = s->>'label',
    hotspot = s->>'hotspot',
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
