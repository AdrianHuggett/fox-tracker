-- Applied 3 Dec 2026 (migration clear_profile_emails_20261203), at Adrian's request.
update public.profiles set email = null where email is not null;
revoke update (email) on public.profiles from authenticated;
