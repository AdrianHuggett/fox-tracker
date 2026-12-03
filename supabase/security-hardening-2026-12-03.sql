-- Applied 3 Dec 2026 (migration security_hardening_grants_20261203), after Adrian's "corrige tout" following the audit.
-- Anonymous visitors need nothing: the app requires sign-in. RLS already refused them; this removes the rights too.
revoke all on public.baselines, public.item_template, public.pack_contents, public.packs, public.settings, public.user_items, public.user_packs, public.profiles from anon;
-- Signed-in members keep read/write where the policies allow it, but never TRUNCATE, REFERENCES or TRIGGER.
revoke truncate, references, trigger on public.baselines, public.item_template, public.pack_contents, public.packs, public.settings, public.user_items, public.user_packs, public.user_exchanges, public.user_layouts, public.profiles from authenticated;
-- In-game data is read-only for members: only the wos-sync function (service role) writes it.
revoke insert, update, delete, truncate, references, trigger on public.wos_players, public.wos_sync_state from authenticated;
-- is_admin(): fixed search_path, callable only by signed-in users (RLS policies run as the signed-in role).
alter function public.is_admin() set search_path = public;
revoke execute on function public.is_admin() from public, anon;
grant execute on function public.is_admin() to authenticated;
-- A saved layout cannot exceed 2 MB (the largest today is about 10 KB).
alter table public.user_layouts add constraint user_layouts_data_size check (octet_length(data::text) <= 2000000);
