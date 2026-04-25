import type {
  CompareResult,
  Currency,
  Favorite,
  SearchHit,
  Server,
  Shop,
  ShopPriceRow,
} from "./types";
import { getInitData } from "./telegram";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("X-Telegram-Init-Data", getInitData());
  if (init.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  // Lightweight offline-first cache: for GETs, fall back to stale cached data.
  const isGet = !init.method || init.method.toUpperCase() === "GET";
  const cacheKey = `cache:${path}`;

  try {
    const resp = await fetch(`${BASE_URL}${path}`, { ...init, headers });
    if (!resp.ok) {
      const text = await resp.text().catch(() => resp.statusText);
      throw new ApiError(text || resp.statusText, resp.status);
    }
    if (resp.status === 204) return undefined as unknown as T;
    const data = (await resp.json()) as T;
    if (isGet) {
      try {
        localStorage.setItem(cacheKey, JSON.stringify(data));
      } catch {
        // quota exceeded etc — just skip caching
      }
    }
    return data;
  } catch (err) {
    if (isGet) {
      const cached = localStorage.getItem(cacheKey);
      if (cached) return JSON.parse(cached) as T;
    }
    throw err;
  }
}

export const api = {
  listServers: () => request<Server[]>("/servers"),
  listShops: (serverId: number) => request<Shop[]>(`/servers/${serverId}/shops`),
  listShopPrices: (shopId: number) => request<ShopPriceRow[]>(`/shops/${shopId}/prices`),
  search: (params: {
    q?: string;
    server_id?: number;
    category?: string;
    currency?: Currency;
    min_amount?: string;
    max_amount?: string;
    in_stock_only?: boolean;
    limit?: number;
  }) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== "" && v !== false) qs.set(k, String(v));
    });
    const query = qs.toString();
    return request<SearchHit[]>(`/search${query ? `?${query}` : ""}`);
  },
  compareItem: (itemId: number, currency: Currency = "cash") =>
    request<CompareResult>(`/compare/${itemId}?currency=${currency}`),
  listFavorites: () => request<Favorite[]>("/favorites"),
  addFavorite: (itemId: number, threshold?: string) =>
    request<Favorite>("/favorites", {
      method: "POST",
      body: JSON.stringify({ item_id: itemId, threshold: threshold ?? null }),
    }),
  removeFavorite: (itemId: number) =>
    request<void>(`/favorites/${itemId}`, { method: "DELETE" }),
};
