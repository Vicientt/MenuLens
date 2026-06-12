-- US state + city lookup (seed from US Census Bureau Gazetteer Places).
-- Safe to re-run.

create table if not exists us_states (
  code text primary key check (char_length(code) = 2),
  name text not null,
  created_at timestamptz not null default now()
);

create table if not exists us_cities (
  geoid text primary key,
  state_code text not null references us_states (code),
  name text not null,
  census_name text not null,
  normalized_name text not null,
  created_at timestamptz not null default now(),
  unique (state_code, normalized_name, geoid)
);

create index if not exists idx_us_cities_state on us_cities (state_code);
create index if not exists idx_us_cities_state_name on us_cities (state_code, name);
create index if not exists idx_us_cities_state_normalized on us_cities (state_code, normalized_name);

alter table us_states enable row level security;
alter table us_cities enable row level security;

do $$
begin
  if not exists (
    select 1 from pg_policies where tablename = 'us_states' and policyname = 'us_states_read'
  ) then
    create policy "us_states_read" on us_states for select using (true);
  end if;
  if not exists (
    select 1 from pg_policies where tablename = 'us_cities' and policyname = 'us_cities_read'
  ) then
    create policy "us_cities_read" on us_cities for select using (true);
  end if;
end $$;
