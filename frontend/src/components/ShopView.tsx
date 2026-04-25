import { useTranslation } from "react-i18next";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { Empty, ErrorBox, Loading } from "./Loading";
import { localizedName } from "./i18nHelpers";
import { useAsync } from "./useAsync";

function formatDate(iso: string, lang: string): string {
  try {
    return new Date(iso).toLocaleString(lang === "ru" ? "ru-RU" : "en-GB");
  } catch {
    return iso;
  }
}

export default function ShopView() {
  const { t, i18n } = useTranslation();
  const { shopId } = useParams();
  const id = Number(shopId);
  const { data, error, loading, reload } = useAsync(() => api.listShopPrices(id), [id]);

  if (loading) return <Loading />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!data?.length) return <Empty text={t("items.empty")} />;

  return (
    <section>
      <h2 className="text-sm uppercase tracking-wider text-tg-hint mb-2">
        {t("items.title")}
      </h2>
      <ul className="divide-y divide-tg-secondary">
        {data.map(({ item, price }) => (
          <li key={item.id} className="py-3 flex items-center justify-between gap-3">
            <div className="min-w-0">
              <div className="font-medium truncate">{localizedName(item, i18n.language)}</div>
              <div className="text-xs text-tg-hint">
                {t(`common.currency.${price.currency}`)} ·{" "}
                {t("common.updatedAt", { when: formatDate(price.valid_from, i18n.language) })}
              </div>
            </div>
            <div className="flex items-center gap-3 shrink-0">
              <div className="font-semibold tabular-nums">{price.amount}</div>
              <Link
                to={`/compare/${item.id}?currency=${price.currency}`}
                className="text-xs px-2 py-1 rounded bg-tg-button text-tg-buttonText"
              >
                ⇄
              </Link>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
