# Feature 2 — Menu Upload & OpenAI Vision Parse

## Purpose

User có thể chụp menu ở quán local không có nutrition facts. App đọc menu thành **danh
sách món có cấu trúc** (structured list of menu items).

## User workflow

1. User selects a restaurant.
2. If the restaurant has no menu, user uploads a menu photo.
3. App processes the image.
4. App shows the list of items it read.
5. User can confirm or lightly edit if parsing is wrong.

## Backend workflow

1. Receive image.
2. Generate `image_hash`.
3. Check `menu_scan_cache`.
4. If `image_hash` exists → reuse parsed menu.
5. If not → send the image to the OpenAI vision model through LangChain.
6. Receive structured menu items plus raw visible menu text.
7. Save `menus` and `menu_items` to the database.

## Tech stack

- **Frontend:** Next.js file upload / camera upload
- **Storage:** Supabase Storage (MVP) or Cloudflare R2 (later)
- **Image parsing:** OpenAI vision model through LangChain
- **Backend:** FastAPI
- **AI parsing:** LangChain + OpenAI
- **Database:** Supabase Postgres

## Required data

Table `menus`:

```text
id
restaurant_id
menu_version
source_type
raw_text
normalized_text_hash
image_hash
is_active
created_at
updated_at
```

Table `menu_items`:

```text
id
menu_id
name
description
price
category
cuisine_type
created_at
```

Table `menu_scan_cache`:

```text
image_hash
normalized_text_hash
menu_id
ocr_result
created_at
```

## Optimization

- Same menu image already uploaded → **don't parse again** (`image_hash`).
- Menu text matches an existing menu → **don't call the LLM again** (`normalized_text_hash`).

## Failure handling

If the parser fails, show any **raw visible text** captured and let the user manually edit menu items.
