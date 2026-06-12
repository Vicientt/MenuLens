-- Persist dish classification on menu_items at save time (no re-classify on read).
-- Safe to re-run.

alter table menu_items
  add column if not exists dish_group text references dish_templates (dish_group),
  add column if not exists meal_course text references dish_courses (code),
  add column if not exists calorie_min int,
  add column if not exists calorie_max int,
  add column if not exists classification_confidence text;
