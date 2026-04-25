import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";
import { api } from "../api";
import { haptic } from "../telegram";
import { Empty, ErrorBox, Loading } from "./Loading";
import { localizedName } from "./i18nHelpers";
import { useAsync } from "./useAsync";

export default function ServerPicker() {
  const { t, i18n } = useTranslation();
  const { data, error, loading, reload } = useAsync(() => api.listServers(), []);

  if (loading) return <Loading />;
  if (error) return <ErrorBox message={error} onRetry={reload} />;
  if (!data?.length) return <Empty text={t("servers.empty")} />;

  return (
    <section>
      <h2 className="text-sm uppercase tracking-wider text-tg-hint mb-2">
        {t("servers.title")}
      </h2>
      <ul className="grid grid-cols-2 gap-2">
        {data.map((s) => (
          <li key={s.id}>
            <Link
              to={`/servers/${s.id}/shops`}
              onClick={() => haptic("light")}
              className="block p-4 rounded-xl bg-tg-secondary hover:opacity-90"
            >
              <div className="text-xs text-tg-hint">#{s.tag ?? s.id}</div>
              <div className="font-medium">{localizedName(s, i18n.language)}</div>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
