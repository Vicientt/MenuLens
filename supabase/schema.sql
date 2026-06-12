-- MenuLens MVP schema — run in Supabase SQL Editor

-- Extensions
create extension if not exists "uuid-ossp";

-- ── Restaurants (global, shared across all users) ───────────────────────────
create table if not exists restaurants (
  id uuid primary key default uuid_generate_v4(),
  name text not null,
  normalized_name text not null,
  city text not null,
  state text not null,
  county text,
  created_by_user_id uuid references auth.users (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (normalized_name, city, state)
);

create index if not exists idx_restaurants_lookup
  on restaurants (normalized_name, city, state);

-- ── Menus ───────────────────────────────────────────────────────────────────
create table if not exists menus (
  id uuid primary key default uuid_generate_v4(),
  restaurant_id uuid not null references restaurants (id) on delete cascade,
  menu_version int not null default 1,
  source_type text not null default 'image_upload',
  raw_text text,
  normalized_text_hash text,
  image_hash text,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists idx_menus_restaurant_active
  on menus (restaurant_id, is_active);

create index if not exists idx_menus_image_hash on menus (image_hash);

-- ── Menu items ──────────────────────────────────────────────────────────────
create table if not exists menu_items (
  id uuid primary key default uuid_generate_v4(),
  menu_id uuid not null references menus (id) on delete cascade,
  name text not null,
  description text,
  price numeric(10, 2),
  category text,
  cuisine_type text,
  dish_group text references dish_templates (dish_group),
  meal_course text references dish_courses (code),
  calorie_min int,
  calorie_max int,
  classification_confidence text,
  created_at timestamptz not null default now()
);

create index if not exists idx_menu_items_menu on menu_items (menu_id);

-- ── Dish courses (high-level menu sections) ────────────────────────────────
create table if not exists dish_courses (
  code text primary key,
  label text not null,
  combo_priority int not null,
  created_at timestamptz not null default now()
);

insert into dish_courses (code, label, combo_priority) values
  ('main', 'Main dish', 1),
  ('drink', 'Drink', 2),
  ('dessert', 'Dessert', 3),
  ('appetizer', 'Appetizer', 4),
  ('other', 'Other', 5)
on conflict (code) do update set
  label = excluded.label,
  combo_priority = excluded.combo_priority;

-- ── Dish templates (knowledge base) ─────────────────────────────────────────
create table if not exists dish_templates (
  id uuid primary key default uuid_generate_v4(),
  dish_group text not null unique,
  meal_course text not null default 'main' references dish_courses (code),
  calorie_min int not null,
  calorie_max int not null,
  protein_score int not null check (protein_score between 1 and 5),
  fullness_score int not null check (fullness_score between 1 and 5),
  oil_risk int not null check (oil_risk between 1 and 5),
  carb_risk int not null check (carb_risk between 1 and 5),
  confidence_default text not null default 'medium',
  reason text not null,
  created_at timestamptz not null default now()
);

-- ── Dish name mappings (cache classifications) ────────────────────────────────
create table if not exists dish_name_mappings (
  id uuid primary key default uuid_generate_v4(),
  dish_name text not null,
  normalized_dish_name text not null unique,
  dish_group text not null references dish_templates (dish_group),
  confidence text not null default 'medium',
  source text not null default 'seed',
  created_at timestamptz not null default now()
);

create index if not exists idx_dish_mappings_normalized
  on dish_name_mappings (normalized_dish_name);

-- menu_scan_cache removed — one-shot upload; parsed items saved to menu_items only.

-- recommendation_cache removed — score from published menu_items each request.

-- ── Saved restaurants (per user) ────────────────────────────────────────────
-- Row in this table = saved; delete row = unsaved. user_id = auth.users.id
create table if not exists saved_restaurants (
  user_id text not null,
  restaurant_id uuid not null references restaurants (id) on delete cascade,
  label text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  primary key (user_id, restaurant_id)
);

-- ── Updated_at trigger ────────────────────────────────────────────────────────
create or replace function set_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

create trigger restaurants_updated_at
  before update on restaurants
  for each row execute function set_updated_at();

create trigger menus_updated_at
  before update on menus
  for each row execute function set_updated_at();

-- ── Row Level Security (basic) ────────────────────────────────────────────────
alter table restaurants enable row level security;
alter table menus enable row level security;
alter table menu_items enable row level security;
alter table saved_restaurants enable row level security;
alter table dish_courses enable row level security;
alter table dish_templates enable row level security;
alter table dish_name_mappings enable row level security;

-- Public read for shared restaurant data; writes via service role (backend)
create policy "restaurants_read" on restaurants for select using (true);
create policy "menus_read" on menus for select using (true);
create policy "menu_items_read" on menu_items for select using (true);
create policy "dish_courses_read" on dish_courses for select using (true);
create policy "dish_templates_read" on dish_templates for select using (true);
create policy "dish_mappings_read" on dish_name_mappings for select using (true);

-- Saved restaurants: backend writes via service role; reads open for MVP
create policy "saved_restaurants_read" on saved_restaurants for select using (true);

-- ── US location lookup (Census Gazetteer Places) ─────────────────────────────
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

create policy "us_states_read" on us_states for select using (true);
create policy "us_cities_read" on us_cities for select using (true);
