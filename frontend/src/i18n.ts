import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import en from "./locales/en.json";
import ru from "./locales/ru.json";
import { getLanguage } from "./telegram";

const DEFAULT = (import.meta.env.VITE_DEFAULT_LOCALE as string | undefined) ?? "ru";

function pickLng(): string {
  const tg = getLanguage();
  if (tg?.startsWith("ru")) return "ru";
  if (tg?.startsWith("en")) return "en";
  return DEFAULT;
}

i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en },
    ru: { translation: ru },
  },
  lng: pickLng(),
  fallbackLng: "en",
  interpolation: { escapeValue: false },
});

export default i18n;
