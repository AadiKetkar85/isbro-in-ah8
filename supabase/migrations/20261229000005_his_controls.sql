-- His own switches: Ghost mode with an end time, his building on the map, and deleting his history.
alter table public.status add column ghost_until timestamptz;

-- Ghost mode and deleting both forget where he is and end the visit that is open, so afterwards nothing says where he was meanwhile.
-- evidence_at makes the server ignore reports his phone kept back from before this moment.
create function public.his_change(what text, at bigint, until bigint default null, yes boolean default null)
returns void language plpgsql set search_path = '' as $$
declare moment timestamptz := to_timestamp(at);
begin
  -- The row is locked first, so a report that arrives at the same time comes fully before this or is redone after it.
  perform 1 from public.status where id for update;
  if what = 'home' then
    update public.status set show_home = yes where id and yes is not null;
    return;
  elsif what = 'expire' then
    update public.status set ghost = false, evidence_at = ghost_until, ghost_until = null, version = version + 1
      where id and ghost and ghost_until <= moment;
    return;
  elsif what = 'show' then
    update public.status set ghost = false, evidence_at = moment, ghost_until = null, version = version + 1 where id and ghost;
    return;
  elsif what not in ('ghost', 'delete') then
    raise exception 'unknown change';
  end if;
  update public.status set
    ghost = ghost or what = 'ghost',
    ghost_until = case when what = 'ghost' then to_timestamp(until) else ghost_until end,
    label = null, hotspot = null, dot_lat = null, dot_lon = null, distance_km = null, since = null, evidence_at = moment, outside_since = null,
    crossed_zone = null, crossed_event = null, crossed_at = null, version = version + 1
  where id;
  if what = 'delete' then delete from public.visits where true;
  else update public.visits set left_at = greatest(entered_at, moment) where left_at is null;
  end if;
end $$;
revoke all on function public.his_change(text, bigint, bigint, boolean) from public, anon, authenticated;
grant execute on function public.his_change(text, bigint, bigint, boolean) to service_role;
