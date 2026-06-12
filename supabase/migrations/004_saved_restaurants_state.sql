-- Track save/unsave timestamps on saved_restaurants (row presence = saved).

alter table saved_restaurants
  add column if not exists updated_at timestamptz not null default now();

comment on table saved_restaurants is
  'User bookmarks. Row exists = saved; delete row = unsaved. user_id = auth.users.id';

drop trigger if exists saved_restaurants_updated_at on saved_restaurants;
create trigger saved_restaurants_updated_at
  before update on saved_restaurants
  for each row execute function set_updated_at();
