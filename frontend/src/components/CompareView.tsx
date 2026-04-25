import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { useParams, useSearchParams } from "react-router-dom";
import { api } from "../api";
import type { Currency, Favorite } from "../types";
import { haptic } from "../telegram";
import { Empty, ErrorBox, Loading } from "./Loading";
import { localizedName } from "./i18nHelpers";
import { useAsync } from "./useAsync";

export default function CompareView() {
  const { t, i18n } = useTranslation();
  const { itemId } = useParams();
  const [search] = useSearchParams();
  const id = Number(itemId);
  const currency = (search.get("currency") as Currency) || "cash";

  const { data, error, loading, reload } = useAsync(
    () => api.compareItem(id, currency),
    [id, currency],
  );
  const [favs, setFavs] = useState<Favorite[]>([]);
  useEffect(() => {
    api.listFavorites().then(setFavs).catch(() => setFavs([]));
  }, []);

  if (loading) return <Loading />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!data || data.rows.length === 0) return <Empty text={t("items.empty")} />;

  const isFav = favs.some((f) => f.item_id === id);

  const toggleFav = async () => {
    haptic("medium");
    if (isFav) {
      await api.removeFavorite(id);
      setFavs((prev) => prev.filter((f) => f.item_id !== id));
    } else {
      const f = await api.addFavorite(id);
      setFavs((prev) => [...prev, f]);
    }
  };

  return (
    <section className="space-y-3">
      <header className="flex items-center justify-between gap-3">
        <div className="min-w-0">
          <h2 className="font-semibold truncate">
            {localizedName(data.item, i18n.language)}
          </h2>
          <div className="text-xs text-tg-hint">
            {t("compare.title")} · {t(`common.currency.${data.currency}`)}
          </div>
        </div>
        <button
          onClick={toggleFav}
          className="px-3 py-1.5 rounded bg-tg-button text-tg-buttonText text-sm"
        >
          {isFav ? t("favorites.remove") : t("favorites.add")}
        </button>
      </header>

      <table className="w-full text-sm">
        <thead>
          <tr className="text-left text-tg-hint">
            <th className="py-2">#</th>
            <th>{t("search.filters.server")}</th>
            <th className="text-right">{t("items.title")}</th>
            <th className="text-right">{t("compare.diffVsCheapest")}</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-tg-secondary">
          {data.rows.map((r) => (
            <tr key={r.price.id} className={r.is_min ? "text-green-400" : r.is_max ? "text-red-400" : ""}>
              <td className="py-2 tabular-nums">{r.server.tag ?? r.server.id}</td>
              <td className="truncate max-w-[8rem]">
                {localizedName(r.server, i18n.language)}
              </td>
              <td className="text-right tabular-nums">{r.price.amount}</td>
              <td className="text-right tabular-nums">
                {r.is_min ? "—" : `+${r.diff_abs} (${r.diff_pct.toFixed(1)}%)`}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
