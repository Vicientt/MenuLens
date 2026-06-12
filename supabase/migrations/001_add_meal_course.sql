-- Run once in Supabase SQL Editor if seed fails with:
--   Could not find the 'meal_course' column of 'dish_templates'
--
-- Safe to re-run (uses IF NOT EXISTS / ON CONFLICT).

-- ── dish_courses lookup table ───────────────────────────────────────────────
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

-- ── meal_course on dish_templates ─────────────────────────────────────────
alter table dish_templates
  add column if not exists meal_course text default 'main';

update dish_templates
set meal_course = 'main'
where meal_course is null;

alter table dish_templates
  alter column meal_course set not null;

do $$
begin
  if not exists (
    select 1 from pg_constraint
    where conname = 'dish_templates_meal_course_fkey'
  ) then
    alter table dish_templates
      add constraint dish_templates_meal_course_fkey
      foreign key (meal_course) references dish_courses (code);
  end if;
end $$;

-- RLS (match schema.sql)
alter table dish_courses enable row level security;

do $$
begin
  if not exists (
    select 1 from pg_policies
    where tablename = 'dish_courses' and policyname = 'dish_courses_read'
  ) then
    create policy "dish_courses_read" on dish_courses for select using (true);
  end if;
end $$;
