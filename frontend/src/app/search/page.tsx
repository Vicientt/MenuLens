"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { CityCombobox } from "@/components/CityCombobox";
import { StateCombobox } from "@/components/StateCombobox";
import { Button, Card, Input, PageShell } from "@/components/ui";
import { createRestaurant, suggestRestaurants } from "@/lib/api";
import type { RestaurantMatch } from "@/lib/types";

export default function SearchPage() {
  const router = useRouter();
  const { user } = useAuth();
  const [stateCode, setStateCode] = useState("");
  const [stateDisplay, setStateDisplay] = useState("");
  const [city, setCity] = useState("");
  const [name, setName] = useState("");
  const [suggestions, setSuggestions] = useState<RestaurantMatch[]>([]);
  const [searching, setSearching] = useState(false);
  const [selected, setSelected] = useState<RestaurantMatch | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const stateValid = stateCode.length === 2;

  useEffect(() => {
    if (!stateValid) {
      setSuggestions([]);
      return;
    }

    const timer = setTimeout(async () => {
      setSearching(true);
      setError("");
      try {
        const res = await suggestRestaurants({
          state: stateCode,
          city: city.trim() || undefined,
          name: name.trim() || undefined,
        });
        setSuggestions(res.results);
        if (selected && !res.results.find((r) => r.restaurant_id === selected.restaurant_id)) {
          setSelected(null);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Search failed");
        setSuggestions([]);
      } finally {
        setSearching(false);
      }
    }, 300);

    return () => clearTimeout(timer);
  }, [stateCode, city, name, stateValid]);

  function handleStateChange(code: string, display: string) {
    setStateCode(code);
    setStateDisplay(display);
    setCity("");
    setSelected(null);
  }

  function goToRecommend(restaurantId: string) {
    const target = `/recommend?restaurantId=${restaurantId}`;
    if (!user) {
      router.push(`/login?redirect=${encodeURIComponent(target)}`);
      return;
    }
    router.push(target);
  }

  function proceed(match: RestaurantMatch) {
    if (match.has_active_menu) {
      goToRecommend(match.restaurant_id);
    } else {
      router.push(`/menus/upload?restaurantId=${match.restaurant_id}`);
    }
  }

  async function handleCreateNew() {
    if (!name.trim() || !city.trim() || stateCode.length !== 2) {
      setError("Enter restaurant name, city, and state.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const res = await createRestaurant({
        name: name.trim(),
        city: city.trim(),
        state: stateCode,
      });
      router.push(`/menus/upload?restaurantId=${res.restaurant_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add restaurant");
      setLoading(false);
    }
  }

  const showNoResults =
    stateValid && name.trim().length >= 2 && !searching && suggestions.length === 0;

  return (
    <PageShell
      title="Search"
      subtitle="Pick a state, then city and restaurant name — we'll show matches or let you add a new place and upload its menu."
    >
      <div className="grid gap-4">
        <StateCombobox
          value={stateDisplay}
          code={stateCode}
          onChange={handleStateChange}
        />

        <CityCombobox
          stateCode={stateCode}
          value={city}
          onChange={(next) => {
            setCity(next);
            setSelected(null);
          }}
          disabled={!stateValid}
        />

        <Input
          label="Restaurant name"
          value={name}
          onChange={(e) => {
            setName(e.target.value);
            setSelected(null);
          }}
          placeholder="Restaurant name"
          disabled={!stateValid}
        />
      </div>

      <div className="mt-8 grid gap-4">
        {searching ? <p className="text-sm text-muted">Searching...</p> : null}
        {error ? <p className="text-sm text-danger">{error}</p> : null}

        {suggestions.length > 0 ? (
          <div className="grid gap-3">
            <p className="text-sm font-medium text-foreground">
              {suggestions.length} restaurant{suggestions.length === 1 ? "" : "s"} found
            </p>
          {suggestions.map((match) => (
            <Card key={match.restaurant_id}>
              <button
                type="button"
                className="w-full text-left transition-opacity hover:opacity-80"
                onClick={() => setSelected(match)}
              >
                <p className="font-medium text-foreground">{match.name}</p>
                <p className="text-sm text-muted">
                  {match.city}, {match.state}
                </p>
                <p className="mt-1 text-xs text-muted-light">
                  {match.has_active_menu ? "Menu on file" : "Menu not uploaded yet"}
                </p>
              </button>
              {selected?.restaurant_id === match.restaurant_id ? (
                <div className="mt-3 flex flex-wrap gap-2">
                  {match.has_active_menu ? (
                    <Button href={`/restaurants/${match.restaurant_id}/menu`}>
                      View menu
                    </Button>
                  ) : null}
                  <Button
                    onClick={() => proceed(match)}
                    variant={match.has_active_menu ? "ghost" : "primary"}
                  >
                    {match.has_active_menu ? "Get recommendation" : "Upload menu"}
                  </Button>
                </div>
              ) : null}
            </Card>
          ))}
          </div>
        ) : null}

        {showNoResults ? (
          <Card>
            <p className="text-sm text-muted">
              No match for <strong className="text-foreground">{name}</strong>
              {city ? ` in ${city}` : ""}, {stateCode}.
            </p>
            <div className="mt-4">
              <Button onClick={handleCreateNew} disabled={loading || !city.trim()}>
                {loading ? "Adding..." : "Add restaurant"}
              </Button>
            </div>
          </Card>
        ) : null}
      </div>
    </PageShell>
  );
}
