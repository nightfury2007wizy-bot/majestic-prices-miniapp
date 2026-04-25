import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import { api } from "../api";
import type { Currency } from "../types";
import { Empty, ErrorBox, Loading } from "./Loading";
import { localizedName } from "./i18nHelpers";
import { useAsync } from "./useAsync";

const CATEGORIES = [
  "convenience", "clothing", "tools", "gas", "weapons",
  "tuning", "barber", "furniture", "fishing",
];
const CURRENCIES: Currency[] = ["cash", "virtual", "donate"];

export default function SearchView() {
  const { t, i18n } = useTranslation();
  const [q, setQ] = useState("");
  const [category, setCategory] = useState<string>("");
  const [currency, setCurrency] = useState<Currency | "">("");
  const [inStockOnly, setInStockOnly] = useState(false);

  const params = useMemo(
    () => ({
      q,
      category: category || undefined,
      currency: (currency || undefined) as Currency | undefined,
      in_stock_only: inStockOnly || undefined,
    }),
    [q, category, currency, inStockOnly],
  );
  const { data, error, loading, reload } = useAsync(() => api.search(params), [
    params.q, params.category, params.currency, params.in_stock_only,
  ]);

  return (
    <section className="space-y-3">
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder={t("search.placeholder")}
        className="w-full px-3 py-2 rounded-lg bg-tg-secondary placeholder:text-tg-hint outline-none"
      />
      <div className="flex flex-wrap gap-2">
        <select
          className="px-2 py-1 rounded bg-tg-secondary text-sm"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        >
          <option value="">{t("search.filters.category")}</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>
              {t(`shops.category.${c}`, { defaultValue: c })}
            </option>
          ))}
        </select>
        <select
          className="px-2 py-1 rounded bg-tg-secondary text-sm"
          value={currency}
          onChange={(e) => setCurrency(e.target.value as Currency | "")}
        >
          <option value="">{t("search.filters.currency")}</option>
          {CURRENCIES.map((c) => (
            <option key={c} value={c}>{t(`common.currency.${c}`)}</option>
          ))}
        </select>
        <label className="flex items-center gap-2 text-sm text-tg-hint">
          <input
            type="checkbox"
            checked={inStockOnly}
            onChange={(e) => setInStockOnly(e.target.checked)}
          />
          {t("search.filters.inStockOnly")}
        </label>
        {(q || category || currency || inStockOnly) && (
          <button
            onClick={() => { setQ(""); setCategory(""); setCurrency(""); setInStockOnly(false); }}
            className="px-2 py-1 rounded bg-tg-button text-tg-buttonText text-sm"
          >
            {t("search.filters.reset")}
          </button>
        )}
      </div>

      {loading && <Loading />}
      {error && <ErrorBox message={error} onRetry={reload} />}
      {!loading && !error && data?.length === 0 && <Empty text={t("search.empty")} />}
      {!loading && !error && data && data.length > 0 && (
        <ul className="divide-y divide-tg-secondary">
          {data.map((hit) => (
            <li key={hit.price.id} className="py-3">
              <Link
                to={`/compare/${hit.item.id}?currency=${hit.price.currency}`}
                className="flex items-center justify-between gap-3"
              >
                <div className="min-w-0">
                  <div className="font-medium truncate">
                    {localizedName(hit.item, i18n.language)}
                  </div>
                  <div className="text-xs text-tg-hint truncate">
                    {localizedName(hit.server, i18n.language)} ·{" "}
                    {localizedName(hit.shop, i18n.language)}
                  </div>
                </div>
                <div className="font-semibold tabular-nums shrink-0">
                  {hit.price.amount}
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
