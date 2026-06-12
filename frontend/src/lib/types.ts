export type GoalType =
  | "cutting"
  | "maintain"
  | "bulking"
  | "high_protein"
  | "under_calories"
  | "budget"
  | "filling";

export interface RestaurantMatch {
  restaurant_id: string;
  name: string;
  city: string;
  state: string;
  has_active_menu: boolean;
  active_menu_id?: string | null;
}

export interface MenuItem {
  id?: string;
  name: string;
  description?: string | null;
  price?: number | null;
  category?: string | null;
  dish_group?: string | null;
  meal_course?: string | null;
  calorie_min?: number | null;
  calorie_max?: number | null;
  classification_confidence?: string | null;
}

export interface RankedItem {
  menu_item_id: string;
  name: string;
  dish_group: string;
  meal_course: string;
  calorie_min: number;
  calorie_max: number;
  confidence: string;
  score: number;
  tier: string;
  reason_codes: string[];
  price?: number | null;
}

export interface CourseRecommendations {
  meal_course: string;
  items: RankedItem[];
}

export interface ComboRecommendation {
  items: RankedItem[];
  total_calorie_min: number;
  total_calorie_max: number;
  total_price?: number | null;
  stopped_reason?: string | null;
}

export interface RecommendResponse {
  restaurant_id: string;
  menu_id: string;
  goal: GoalType;
  best: RankedItem[];
  okay: RankedItem[];
  avoid: RankedItem[];
  by_course: CourseRecommendations[];
  combo?: ComboRecommendation | null;
  explanation: string;
}

export interface SavedRestaurant {
  restaurant_id: string;
  name: string;
  city: string;
  state: string;
  label?: string | null;
  has_active_menu: boolean;
}

export interface ActiveMenu {
  restaurant_id: string;
  restaurant_name: string;
  city: string;
  state: string;
  menu_id: string;
  menu_version: number;
  items: MenuItem[];
}

export interface UsState {
  code: string;
  name: string;
}

export interface UsCity {
  geoid: string;
  state_code: string;
  name: string;
  census_name: string;
}
