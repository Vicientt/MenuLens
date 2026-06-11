# 11 — Theme & Design System

Visual language for MenuLens. This is a **responsive web app** (not a native mobile app),
built mobile-friendly first because users often open it in a phone browser to scan menus —
but it must also look great on desktop. It should feel **fresh, trustworthy, and calm** —
healthy without being clinical, appetizing without being junk-foody.

Stack: Tailwind CSS + shadcn/ui. Tokens below are defined as CSS variables so shadcn
components pick them up automatically.

---

## 1. Brand personality

| Trait | Meaning for UI |
| --- | --- |
| Fresh | Green-forward palette, airy spacing, rounded shapes. |
| Trustworthy | Clear hierarchy, honest ranges (never fake precision). |
| Energetic | A warm accent for CTAs and highlights. |
| Calm | Lots of neutral surface, restrained color usage. |

---

## 2. Color palette

### Brand

| Token | Hex | Use |
| --- | --- | --- |
| `primary` | `#16A34A` (green-600) | Primary buttons, active states, brand. |
| `primary-foreground` | `#FFFFFF` | Text/icons on primary. |
| `accent` | `#F97316` (orange-500) | Appetite accent, secondary CTAs, highlights. |
| `accent-foreground` | `#FFFFFF` | Text/icons on accent. |

### Goal / recommendation semantics

These map directly to the recommendation output (best / okay / avoid):

| Token | Hex | Meaning |
| --- | --- | --- |
| `success` (Best choice) | `#16A34A` green-600 | "Best order" cards. |
| `warning` (Okay choice) | `#F59E0B` amber-500 | "Okay / be careful" cards. |
| `danger` (Avoid today) | `#DC2626` red-600 | "Avoid today" cards. |

### Risk chips (oil / carb / calorie risk)

| Risk level | Color |
| --- | --- |
| low | green-100 bg / green-700 text |
| medium | amber-100 bg / amber-700 text |
| high | red-100 bg / red-700 text |

### Neutrals (light mode)

| Token | Hex |
| --- | --- |
| `background` | `#FAFAF9` (warm stone-50) |
| `surface` / `card` | `#FFFFFF` |
| `border` | `#E7E5E4` (stone-200) |
| `muted` | `#F5F5F4` (stone-100) |
| `foreground` | `#1C1917` (stone-900) |
| `muted-foreground` | `#78716C` (stone-500) |

### Neutrals (dark mode)

| Token | Hex |
| --- | --- |
| `background` | `#0C0A09` (stone-950) |
| `surface` / `card` | `#1C1917` (stone-900) |
| `border` | `#292524` (stone-800) |
| `foreground` | `#FAFAF9` |
| `muted-foreground` | `#A8A29E` (stone-400) |
| `primary` | `#22C55E` (green-500, brighter for contrast) |

> Use a **warm** neutral (stone) rather than cool gray — it pairs better with the food
> accent and feels less clinical.

---

## 3. Typography

- **Font:** `Inter` (or `Geist`) for UI; system fallback `ui-sans-serif`.
- **Numbers:** enable tabular figures for calorie ranges and prices (`font-variant-numeric: tabular-nums`).

| Role | Size / weight |
| --- | --- |
| Display / hero | 32–40px, weight 700 |
| H1 page title | 24px, weight 700 |
| H2 section | 20px, weight 600 |
| Body | 16px, weight 400 |
| Small / meta | 14px, weight 400 |
| Caption / chip | 12px, weight 500 |

Calorie range emphasis example: number in `text-lg font-semibold`, the `–` and unit in
`text-muted-foreground`.

---

## 4. Shape, spacing, elevation

- **Radius:** `--radius: 0.75rem` (12px). Cards `rounded-2xl`, buttons/inputs `rounded-xl`,
  chips `rounded-full`.
- **Spacing scale:** Tailwind default (4px base). Card padding `p-4` mobile, `p-6` desktop.
- **Elevation:** keep flat. Use `border` + subtle `shadow-sm`; reserve `shadow-md` for
  modals/sheets only.
- **Touch targets:** min height 44px for buttons/inputs (comfortable for phone-browser taps).
- **Responsive layout:** single-column on narrow viewports; expand to multi-column
  (e.g. side-by-side cards, restaurant comparison grid) on desktop breakpoints.

---

## 5. Core component patterns

### Recommendation result card

```text
┌─────────────────────────────────────┐
│ [BEST]  Tom Yum + Som Tam + ½ rice   │   ← success-colored badge
│ 550–800 cal · medium confidence      │   ← tabular numbers, muted unit
│ [low oil] [low carb] [high volume]   │   ← risk/reason chips
│ Why: soup/salad-based, high volume…  │   ← explanation (muted-foreground)
│              [ View order script → ] │   ← accent text button
└─────────────────────────────────────┘
```

- Best → left border / badge in `success`.
- Okay → `warning`. Avoid → `danger`, slightly de-emphasized (lower opacity).

### Goal selector

Segmented control / chips: `cutting · maintain · bulking · high protein · budget ·
filling`. Selected chip = `primary` background.

### Menu upload

Large dashed drop zone with camera icon, `border-dashed border-2`, primary tint on hover.
Always followed by an editable confirmation list (OCR may be wrong).

### Confidence indicator

Small pill: `high` (green), `medium` (amber), `low` (stone) — reinforces that estimates
are ranges, not exact.

---

## 6. Tailwind / CSS variable tokens

Drop into `globals.css` (shadcn convention). Values are HSL so shadcn utilities work.

```css
:root {
  --radius: 0.75rem;

  --background: 60 9% 98%;        /* stone-50 warm */
  --foreground: 24 10% 10%;
  --card: 0 0% 100%;
  --card-foreground: 24 10% 10%;
  --muted: 60 5% 96%;
  --muted-foreground: 25 5% 45%;
  --border: 20 6% 90%;

  --primary: 142 71% 36%;         /* green-600 */
  --primary-foreground: 0 0% 100%;
  --accent: 25 95% 53%;           /* orange-500 */
  --accent-foreground: 0 0% 100%;

  --success: 142 71% 36%;
  --warning: 38 92% 50%;          /* amber-500 */
  --danger: 0 72% 51%;            /* red-600 */
}

.dark {
  --background: 20 14% 4%;        /* stone-950 */
  --foreground: 60 9% 98%;
  --card: 24 10% 10%;
  --muted: 24 10% 10%;
  --muted-foreground: 24 6% 64%;
  --border: 24 10% 15%;
  --primary: 142 71% 45%;         /* green-500 brighter */
}
```

---

## 7. Accessibility

- Maintain WCAG AA contrast (≥ 4.5:1 for body text).
- Never rely on color alone for best/okay/avoid — always pair with a **label** (badge text)
  and/or icon, for colorblind users.
- Respect `prefers-color-scheme` for default light/dark.
- Focus states: visible 2px ring in `primary`.

---

## 8. Iconography & imagery

- **Icons:** `lucide-react` (ships with shadcn). Keep stroke style consistent.
- **Imagery:** menu photos are user-uploaded; display in `rounded-xl` containers with a
  subtle border. Avoid stock food photography in core flows — keep it clean and data-first.
