export type Currency = "cash" | "virtual" | "donate";

export interface Server {
  id: number;
  slug: string;
  name: string;
  name_ru: string | null;
  tag: string | null;
  is_active: boolean;
  sort_order: number;
}

export interface Shop {
  id: number;
  server_id: number;
  slug: string;
  name: string;
  name_ru: string | null;
  category: string;
  icon: string | null;
}

export interface Item {
  id: number;
  slug: string;
  name: string;
  name_ru: string | null;
  icon: string | null;
  category: string | null;
}

export interface Price {
  id: number;
  shop_id: number;
  item_id: number;
  currency: Currency;
  amount: string; // Decimal as string from backend
  in_stock: boolean;
  source: string | null;
  valid_from: string;
  valid_to: string | null;
}

export interface ShopPriceRow {
  item: Item;
  price: Price;
}

export interface SearchHit {
  item: Item;
  shop: Shop;
  server: Server;
  price: Price;
}

export interface CompareRow {
  server: Server;
  shop: Shop;
  price: Price;
  diff_abs: string;
  diff_pct: number;
  is_min: boolean;
  is_max: boolean;
}

export interface CompareResult {
  item: Item;
  currency: Currency;
  rows: CompareRow[];
}

export interface Favorite {
  id: number;
  item_id: number;
  threshold: string | null;
  created_at: string;
}
