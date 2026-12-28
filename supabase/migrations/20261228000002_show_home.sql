-- His switch for the home pin on the group's map. Off unless he has said yes.
-- The location itself is not here: it stays a server secret.
alter table public.status add column show_home boolean not null default false;
