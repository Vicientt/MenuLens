import { API_URL } from "@/lib/config";
import { getAccessToken } from "@/lib/supabase/client";
import type {
  ActiveMenu,
  GoalType,
  MenuItem,
  RecommendResponse,
  RestaurantMatch,
  SavedRestaurant,
  UsCity,
  UsState,
} from "@/lib/types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, init);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const detail = body.detail;
    const message =
      typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? detail.map((d: { msg?: string }) => d.msg).join(", ")
          : `Request failed: ${res.status}`;
    if (res.status === 401) {
      throw new Error("Please sign in to continue");
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

async function authRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const token = await getAccessToken();
  if (!token) {
    throw new Error("Please sign in to continue");
  }
  const headers = new Headers(init?.headers);
  headers.set("Authorization", `Bearer ${token}`);
  return request(path, { ...init, headers });
}

export async function suggestRestaurants(params: {
  state: string;
  city?: string;
  name?: string;
}): Promise<{ results: RestaurantMatch[] }> {
  const qs = new URLSearchParams({ state: params.state });
  if (params.city) qs.set("city", params.city);
  if (params.name) qs.set("name", params.name);
  return request(`/restaurants/suggest?${qs.toString()}`);
}

export async function searchRestaurant(payload: {
  name: string;
  city: string;
  state: string;
  county?: string;
}): Promise<{ match: RestaurantMatch | null }> {
  return request("/restaurants/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function createRestaurant(payload: {
  name: string;
  city: string;
  state: string;
  county?: string;
}): Promise<{ restaurant_id: string }> {
  return request("/restaurants/create", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function parseMenuPage(
  restaurantId: string,
  file: File,
  pageIndex: number
): Promise<{
  restaurant_id: string;
  image_hash: string;
  page_index: number;
  cache_hit: boolean;
  items: MenuItem[];
  raw_text?: string | null;
}> {
  const form = new FormData();
  form.append("restaurant_id", restaurantId);
  form.append("page_index", String(pageIndex));
  form.append("file", file);
  return request("/menus/parse-page", { method: "POST", body: form });
}

export async function getActiveMenu(restaurantId: string): Promise<ActiveMenu> {
  return request(
    `/menus/active?restaurant_id=${encodeURIComponent(restaurantId)}`
  );
}

export async function confirmMenu(payload: {
  restaurant_id: string;
  items: MenuItem[];
  raw_text?: string;
  image_hash?: string;
}): Promise<{
  restaurant_id: string;
  menu_id: string;
  menu_version: number;
  items: MenuItem[];
}> {
  return request("/menus/parse", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function recommendMenu(payload: {
  restaurant_id: string;
  goal: GoalType;
  calories_left?: number;
  budget?: number;
  menu_id?: string;
}): Promise<RecommendResponse> {
  return authRequest("/recommend/menu", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function listSavedRestaurants(): Promise<SavedRestaurant[]> {
  return authRequest("/restaurants/saved");
}

export async function saveRestaurant(payload: {
  restaurant_id: string;
  label?: string;
}): Promise<void> {
  await authRequest("/restaurants/save", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function unsaveRestaurant(restaurantId: string): Promise<void> {
  await authRequest(
    `/restaurants/save?restaurant_id=${encodeURIComponent(restaurantId)}`,
    { method: "DELETE" }
  );
}

export async function getRestaurantSavedStatus(
  restaurantId: string
): Promise<{ restaurant_id: string; saved: boolean }> {
  return authRequest(
    `/restaurants/saved-status?restaurant_id=${encodeURIComponent(restaurantId)}`
  );
}

export async function listStates(params?: {
  q?: string;
  limit?: number;
}): Promise<{ results: UsState[] }> {
  const qs = new URLSearchParams();
  if (params?.q) qs.set("q", params.q);
  if (params?.limit) qs.set("limit", String(params.limit));
  const suffix = qs.toString();
  return request(`/locations/states${suffix ? `?${suffix}` : ""}`);
}

export async function listCities(params: {
  state: string;
  q?: string;
  limit?: number;
}): Promise<{ state_code: string; results: UsCity[] }> {
  const qs = new URLSearchParams({ state: params.state });
  if (params.q) qs.set("q", params.q);
  if (params.limit) qs.set("limit", String(params.limit));
  return request(`/locations/cities?${qs.toString()}`);
}
