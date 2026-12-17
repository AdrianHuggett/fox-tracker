-- Run after fox-map-sharing.sql (17 Dec 2026). Lets Actual map save the Bear Trap team colours
-- (layout.btColors = {"1": "#rrggbb", "2": "#rrggbb"}). Existing maps and permissions stay as they are.
begin;

create or replace function fox_map.check_layout(settings jsonb) returns void
language plpgsql set search_path='' as $$
declare fixture jsonb;
begin
  if jsonb_typeof(settings) is distinct from 'object' or octet_length(settings::text)>500000
     or settings-array['fixtures','cityDetails','anchor','alliances','locks','gen','rebuild','rotation','coords','btColors'] <> '{}'::jsonb
     or jsonb_typeof(settings->'fixtures') is distinct from 'array'
     or jsonb_typeof(settings->'cityDetails') is distinct from 'array'
     or jsonb_typeof(settings->'alliances') is distinct from 'array'
     or jsonb_typeof(settings->'anchor') is distinct from 'object'
     or jsonb_typeof(settings->'locks') is distinct from 'object'
     or jsonb_typeof(settings->'gen') is distinct from 'object'
     or settings ? 'btColors' and (jsonb_typeof(settings->'btColors') is distinct from 'object'
         or (settings->'btColors')-array['1','2'] <> '{}'::jsonb
         or exists (select 1 from jsonb_each(settings->'btColors') c
                    where jsonb_typeof(c.value) is distinct from 'string' or c.value#>>'{}' !~ '^#[0-9a-fA-F]{6}$')) then
    raise exception 'Check map buildings and layout settings.' using errcode='22023';
  end if;
  if jsonb_array_length(settings->'fixtures') > 5000 then
    raise exception 'The map can contain up to 5000 manual objects.' using errcode='22023';
  end if;
  for fixture in select value from jsonb_array_elements(settings->'fixtures') loop
    if jsonb_typeof(fixture) is distinct from 'object' or not (fixture ?& array['type','x','y'])
       or fixture-array['x','y','type','tag'] <> '{}'::jsonb
       or coalesce(fixture->>'type','') not in ('hq','building','node','obstacle')
       or jsonb_typeof(fixture->'x') is distinct from 'number' or jsonb_typeof(fixture->'y') is distinct from 'number'
       or fixture->>'x' !~ '^[0-9]{1,4}$' or fixture->>'y' !~ '^[0-9]{1,4}$'
       or fixture ? 'tag' and (jsonb_typeof(fixture->'tag') is distinct from 'string'
           or fixture->>'tag' !~ '^([[:alnum:]]{1,4}|[?])$') then
      raise exception 'Check the type, tag and coordinates of manually placed objects.' using errcode='22023';
    end if;
  end loop;
end $$;

commit;
