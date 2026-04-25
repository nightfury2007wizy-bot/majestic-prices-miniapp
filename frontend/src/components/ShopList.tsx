import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { Empty, ErrorBox, Loading } from "./Loading";
import { localizedName } from "./i18nHelpers";
import { useAsync } from "./useAsync";

export default function ShopList() {
  const { t, i18n } = useTranslation();
  const { serverId } = useParams();
  const id = Number(serverId);
  const { data, error, loading, reload } = useAsync(() => api.listShops(id), [id]);

  if (loading) return <Loading />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!data?.length) return <Empty text={t("shops.empty")} />;

  // Group by category
  const byCat = data.reduce<Record<string, typeof data>>((acc, shop) => {
    (acc[shop.category] ||= []).push(shop);
    return acc;
  }, {});

  return (
    <section className="space-y-4">
      <h2 className="text-sm uppercase tracking-wider text-tg-hint">{t("shops.title")}</h2>
      {Object.entries(byCat).map(([cat, shops]) => (
        <div key={cat}>
          <div className="text-xs text-tg-accent uppercase tracking-wider mb-1">
            {t(`shops.category.${cat}`, { defaultValue: cat })}
          </div>
          <ul className="space-y-1">
            {shops.map((s) => (
              <li key={s.id}>
                <Link
                  to={`/shops/${s.id}`}
                  className="block px-4 py-3 rounded-lg bg-tg-secondary"
                >
                  {localizedName(s, i18n.language)}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </section>
  );
}
