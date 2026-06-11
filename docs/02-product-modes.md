# 02 — Product Modes

MenuLens has **two core modes**. The key engineering rule that separates them is cost:
saved data is nearly free, while OCR/LLM/image processing costs money.

> **Golden rule: Search restaurant first, scan menu second.**

---

## Mode A — Existing / Saved Restaurant

User has already saved a restaurant in the app. This mode is **cheap and fast**: no OCR,
no menu re-parsing, minimal AI calls.

**Flow**

1. User opens the app.
2. Chooses **"Saved Restaurants"**.
3. App lists saved restaurants (name, city, state).
4. User selects one or more restaurants.
5. User enters today's goal.
6. App uses the menu already stored in the database.
7. App recommends dishes to order.

---

## Mode B — New Menu / New Restaurant

User is at a new restaurant or wants to add a new menu.

**Flow**

1. User chooses **"Scan New Menu"**.
2. App asks for restaurant info **first**:
   - restaurant name
   - city
   - state
   - county (optional)
3. Backend checks the database using:
   - normalized restaurant name
   - city
   - state
4. **If the restaurant already exists:**
   - app asks the user to confirm.
   - if the restaurant has an active menu → use the existing menu.
   - if no menu / menu outdated → user uploads a menu photo.
5. **If the restaurant does not exist:**
   - app creates a new restaurant.
   - user uploads a menu photo.
   - app reads the menu, parses menu items, saves to the database.
6. User enters the goal.
7. App recommends dishes.

---

## Why "search first, scan second"?

Database search is essentially free. OCR + LLM + image processing have real cost. By
forcing a lookup before any scan, we:

- avoid uploading a menu only to discover the restaurant already exists,
- reuse old menu data,
- dramatically reduce API cost.

See [`07-caching-and-optimization.md`](./07-caching-and-optimization.md) for the full
set of cost-saving rules.
