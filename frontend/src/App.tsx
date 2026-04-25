import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import { Link, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import CompareView from "./components/CompareView";
import FavoritesView from "./components/FavoritesView";
import SearchView from "./components/SearchView";
import ServerPicker from "./components/ServerPicker";
import ShopList from "./components/ShopList";
import ShopView from "./components/ShopView";
import { tg } from "./telegram";

export default function App() {
  const { t } = useTranslation();
  const location = useLocation();
  const navigate = useNavigate();

  // Wire Telegram BackButton to react-router's history.
  useEffect(() => {
    const wa = tg();
    if (!wa) return;
    const onBack = () => navigate(-1);
    wa.BackButton.onClick(onBack);
    if (location.pathname !== "/") {
      wa.BackButton.show();
    } else {
      wa.BackButton.hide();
    }
    return () => wa.BackButton.offClick(onBack);
  }, [location.pathname, navigate]);

  return (
    <div className="min-h-screen bg-tg-bg text-tg-text flex flex-col">
      <header className="px-4 py-3 flex items-center justify-between border-b border-tg-secondary">
        <Link to="/" className="font-semibold text-lg">{t("app.title")}</Link>
      </header>

      <main className="flex-1 px-4 py-3">
        <Routes>
          <Route path="/" element={<ServerPicker />} />
          <Route path="/servers/:serverId/shops" element={<ShopList />} />
          <Route path="/shops/:shopId" element={<ShopView />} />
          <Route path="/search" element={<SearchView />} />
          <Route path="/compare/:itemId" element={<CompareView />} />
          <Route path="/favorites" element={<FavoritesView />} />
        </Routes>
      </main>

      <nav className="sticky bottom-0 bg-tg-secondary border-t border-tg-secondary flex text-sm">
        <Link to="/" className="flex-1 py-3 text-center">{t("nav.servers")}</Link>
        <Link to="/search" className="flex-1 py-3 text-center">{t("nav.search")}</Link>
        <Link to="/favorites" className="flex-1 py-3 text-center">{t("nav.favorites")}</Link>
      </nav>
    </div>
  );
}
