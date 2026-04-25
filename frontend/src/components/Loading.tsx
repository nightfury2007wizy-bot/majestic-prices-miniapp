import { useTranslation } from "react-i18next";

export function Loading() {
  const { t } = useTranslation();
  return <div className="py-6 text-center text-tg-hint">{t("common.loading")}</div>;
}

export function ErrorBox({ message, onRetry }: { message: string; onRetry?: () => void }) {
  const { t } = useTranslation();
  return (
    <div className="py-6 text-center space-y-3">
      <div className="text-red-400">{t("common.error", { message })}</div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-4 py-2 rounded bg-tg-button text-tg-buttonText"
        >
          {t("common.retry")}
        </button>
      )}
    </div>
  );
}

export function Empty({ text }: { text: string }) {
  return <div className="py-6 text-center text-tg-hint">{text}</div>;
}
