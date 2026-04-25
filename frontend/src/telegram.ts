// Thin wrapper around window.Telegram.WebApp so the rest of the app doesn't
// have to deal with the untyped global.

// Minimal typing — the official SDK ships with its own richer types via
// @twa-dev/sdk but that package pulls in a runtime import. Since we load
// telegram-web-app.js from a <script> tag in index.html, a tiny local type
// is enough and avoids a runtime dependency here.
interface ThemeParams {
  bg_color?: string;
  text_color?: string;
  hint_color?: string;
  link_color?: string;
  button_color?: string;
  button_text_color?: string;
  secondary_bg_color?: string;
  accent_text_color?: string;
}

interface HapticFeedback {
  impactOccurred: (style: "light" | "medium" | "heavy" | "rigid" | "soft") => void;
  notificationOccurred: (type: "error" | "success" | "warning") => void;
  selectionChanged: () => void;
}

interface MainButton {
  text: string;
  setText: (text: string) => void;
  show: () => void;
  hide: () => void;
  onClick: (cb: () => void) => void;
  offClick: (cb: () => void) => void;
}

interface BackButton {
  show: () => void;
  hide: () => void;
  onClick: (cb: () => void) => void;
  offClick: (cb: () => void) => void;
}

export interface TelegramWebApp {
  initData: string;
  initDataUnsafe: {
    user?: {
      id: number;
      username?: string;
      first_name?: string;
      language_code?: string;
    };
  };
  colorScheme: "light" | "dark";
  themeParams: ThemeParams;
  MainButton: MainButton;
  BackButton: BackButton;
  HapticFeedback: HapticFeedback;
  ready: () => void;
  expand: () => void;
  close: () => void;
  onEvent: (event: string, cb: () => void) => void;
  offEvent: (event: string, cb: () => void) => void;
}

declare global {
  interface Window {
    Telegram?: { WebApp: TelegramWebApp };
  }
}

export function tg(): TelegramWebApp | null {
  return window.Telegram?.WebApp ?? null;
}

export function initTelegram(): void {
  const wa = tg();
  if (!wa) return;
  wa.ready();
  wa.expand();
  applyThemeToCssVars(wa);
  wa.onEvent("themeChanged", () => applyThemeToCssVars(wa));
}

function applyThemeToCssVars(wa: TelegramWebApp) {
  const p = wa.themeParams;
  const set = (name: string, value: string | undefined) => {
    if (value) document.documentElement.style.setProperty(name, value);
  };
  set("--tg-theme-bg-color", p.bg_color);
  set("--tg-theme-text-color", p.text_color);
  set("--tg-theme-hint-color", p.hint_color);
  set("--tg-theme-link-color", p.link_color);
  set("--tg-theme-button-color", p.button_color);
  set("--tg-theme-button-text-color", p.button_text_color);
  set("--tg-theme-secondary-bg-color", p.secondary_bg_color);
  set("--tg-theme-accent-text-color", p.accent_text_color);
  document.documentElement.dataset.theme = wa.colorScheme;
}

export function haptic(kind: "light" | "medium" | "heavy" = "light"): void {
  tg()?.HapticFeedback?.impactOccurred?.(kind);
}

export function getLanguage(): string | undefined {
  return tg()?.initDataUnsafe?.user?.language_code;
}

export function getInitData(): string {
  return tg()?.initData ?? "";
}
