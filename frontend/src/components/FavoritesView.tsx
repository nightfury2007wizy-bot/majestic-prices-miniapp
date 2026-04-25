import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import { api } from "../api";
import { Empty, ErrorBox, Loading } from "./Loading";
import { useAsync } from "./useAsync";

export default function FavoritesView() {
  const { t } = useTranslation();
  const { data, error, loading, reload } = useAsync(() => api.listFavorites(), []);

  if (loading) return <Loading />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!data?.length) return <Empty text={t("favorites.empty")} />;

  return (
    <section className="space-y-2">
      <h2 className="text-sm uppercase tracking-wider text-tg-hint">
        {t("favorites.title")}
      </h2>
      <ul className="divide-y divide-tg-secondary">
        {data.map((f) => (
          <li key={f.id} className="py-3">
            <Link to={`/compare/${f.item_id}`} className="flex justify-between">
              <span>#{f.item_id}</span>
              <span className="text-tg-hint text-sm">
                {f.threshold ? `≤ ${f.threshold}` : "—"}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
