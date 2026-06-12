-- recommendation_cache removed: each request scores from menu_items + fresh LLM explanation.

drop table if exists recommendation_cache;
