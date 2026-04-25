/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        tg: {
          bg: "var(--tg-theme-bg-color, #17212b)",
          text: "var(--tg-theme-text-color, #f5f5f5)",
          hint: "var(--tg-theme-hint-color, #708499)",
          link: "var(--tg-theme-link-color, #6ab3f3)",
          button: "var(--tg-theme-button-color, #5288c1)",
          buttonText: "var(--tg-theme-button-text-color, #ffffff)",
          secondary: "var(--tg-theme-secondary-bg-color, #232e3c)",
          accent: "var(--tg-theme-accent-text-color, #6ab3f3)",
        },
      },
    },
  },
  plugins: [],
};
