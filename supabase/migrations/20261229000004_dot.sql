-- Where he is on campus, for the live map. Only the latest spot is kept, never a trail.
-- The server leaves it empty at home, in other hostels and off campus, and the check below refuses it there.
alter table public.status add column dot_lat double precision;
alter table public.status add column dot_lon double precision;
alter table public.status add constraint dot_only_in_public check (
  (dot_lat is null) = (dot_lon is null) and
  (dot_lat is null or (label is not null and label in ('at_ah8', 'on_campus') and coalesce(hotspot, '') <> 'hostel')));
-- Nothing may be left behind while he is paused.
create function public.clear_dot_in_ghost() returns trigger language plpgsql set search_path = '' as $$
begin
  if new.ghost then new.dot_lat = null; new.dot_lon = null; end if;
  return new;
end $$;
create trigger clear_dot_in_ghost before update on public.status for each row execute function public.clear_dot_in_ghost();

create or replace function public.apply_report(expected_version integer, s jsonb, visit_entered bigint, visit_left bigint)
returns boolean language plpgsql set search_path = '' as $$
begin
  update public.status set
    label = s->>'label',
    hotspot = s->>'hotspot',
    dot_lat = (s->'dot'->>'lat')::double precision,
    dot_lon = (s->'dot'->>'lon')::double precision,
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
