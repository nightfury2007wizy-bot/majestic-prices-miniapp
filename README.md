# Majestic RP — Price Tracker Mini-App

A mobile-first **Telegram Mini-App** that lets Majestic RP (GTA 5 RP) players
browse and compare item prices across **every shop on every server**, with
fast search, filters, and side-by-side server comparison.

## Monorepo layout

```
frontend/   React + TypeScript + Vite + Tailwind + Telegram WebApp SDK
backend/    FastAPI + SQLAlchemy (async) + Alembic-ready schema
bot/        aiogram Telegram bot (`/start`, Mini-App launch, notifications)
scraper/    Pluggable scrapers + APScheduler (cron refresh), push to backend
infra/      (reserved for Terraform / helm etc.)
.github/    CI workflow
```

## Features

- **Multi-server price browser** — pick a server → browse every shop category
  (24/7, clothing, tools, gas, ammu-nation, tuning, barber, furniture, fishing,
  …) → see item name / price / currency / last-updated / source / shop tag.
- **Global search** across all shops and servers, with filters (server,
  category, currency, price range, in-stock) and sort.
- **Server comparison** — pick an item, see prices on every server side-by-side
  with min/max highlighted and absolute + percentage diff vs the cheapest.
- **Favorites / watchlist** persisted to the Telegram user; optional price-alert
  scaffolding via the bot (`bot/bot/notifications.py`).
- **Telegram Mini-App UX** — uses the official `window.Telegram.WebApp`,
  respects theme params (light/dark, accent), reacts to `themeChanged`, wires
  Telegram's `BackButton` to the router, and gives haptic feedback on taps.
- **Offline-first** for already-loaded data (last successful GET is cached in
  `localStorage` and re-served on network failure).
- **I18n** — Russian and English, with RU as the default.
- **Price history** — every price change writes a new `prices` row with
  `valid_from` / `valid_to`, so "price over time" charts can be added cheaply
  later.

## Quick start (Docker)

```bash
cp .env.example .env          # fill in BOT_TOKEN, WEBAPP_URL, BOT_USERNAME
docker compose up --build
```

Then:

- Backend API   →  http://localhost:8000/docs
- Frontend      →  http://localhost:5173
- Postgres      →  localhost:5432 (user/password/db: `majestic`)

On first boot the backend auto-seeds a demo dataset (4 servers × 9 shops × 22
items) so the Mini-App is immediately usable without any scraper setup.

## BotFather configuration

1. Message [@BotFather](https://t.me/BotFather) and create a bot with `/newbot`.
2. Copy the token and put it in `BOT_TOKEN`.
3. Set a Mini-App URL:
   - `/newapp` → pick your bot → enter a short name, description, photo, and
     the `WEBAPP_URL` where this frontend is served over **HTTPS**.
4. Optional: `/setmenubutton` → set a menu button that opens the Mini-App so
   users can launch it directly from the chat header.
5. Restart the bot service (`docker compose restart bot`) after changing
   `BOT_TOKEN` / `WEBAPP_URL`.

Telegram Mini-Apps **must** be served over HTTPS. For local dev you can expose
Vite's port via [`cloudflared`](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/)
or [`ngrok`](https://ngrok.com/) and put the HTTPS URL into `WEBAPP_URL`.

## Auth (Telegram `initData`)

Every authenticated API call sends the raw `window.Telegram.WebApp.initData`
string in the `X-Telegram-Init-Data` header. The backend validates it using the
standard HMAC-SHA256 scheme documented in the
[Telegram Mini-Apps guide](https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app):

1. Split fields by `&`, strip `hash`, join remaining by `\n` sorted by key.
2. `secret_key = HMAC_SHA256(key=b"WebAppData", msg=bot_token)`.
3. Expected `hash = HMAC_SHA256(secret_key, data_check_string).hex()`.
4. Reject if it doesn't match, or if `auth_date` is older than
   `INITDATA_MAX_AGE_SECONDS` (default 24h).

See `backend/app/auth.py` and the tests in `backend/tests/test_auth.py`.

## Local development (without Docker)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export DATABASE_URL=sqlite+aiosqlite:///./dev.db
export BOT_TOKEN=123:REPLACE_ME
uvicorn app.main:app --reload
```

Tests + lint:

```bash
ruff check .
mypy app
pytest -q
```

### Frontend

```bash
cd frontend
npm install
npm run dev                  # http://localhost:5173
npm run lint && npm run typecheck && npm run build
```

### Bot

```bash
cd bot
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export BOT_TOKEN=123:REPLACE_ME WEBAPP_URL=https://your.ngrok.app
python -m bot.main
```

### Scraper

```bash
cd scraper
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export API_BASE_URL=http://localhost:8000 ADMIN_TOKEN=dev-admin-token
python -m scraper.main
```

## Environment variables

See [`.env.example`](./.env.example) — `BOT_TOKEN`, `WEBAPP_URL`, `BOT_USERNAME`,
`DATABASE_URL`, `CORS_ORIGINS`, `ADMIN_TOKENS`, `AUTO_SEED`,
`INITDATA_MAX_AGE_SECONDS`, `VITE_API_BASE_URL`, `VITE_DEFAULT_LOCALE`,
`SCRAPER_CRON`, `SCRAPER_SOURCES`.

## Data model

| Table      | Purpose |
| ---------- | ------- |
| `servers`  | Majestic RP servers (slug, name RU/EN, tag, sort order) |
| `shops`    | Shops per server (category, name RU/EN) |
| `items`    | Catalog of known in-game items |
| `prices`   | Historical prices (amount, currency, `valid_from`/`valid_to`, source) |
| `users`    | Telegram user records (from `initData`) |
| `favorites`| User watchlist (item + optional threshold for alerts) |

`prices` is append-only: `crud.upsert_price()` closes out the current row
(`valid_to = now()`) when a value changes and inserts a new row, so price
history is preserved for "price over time" charts.

## REST API (condensed)

All endpoints require the `X-Telegram-Init-Data` header and reject invalid
signatures. `/admin/*` additionally requires `Authorization: Bearer <token>`
where `<token>` is in `ADMIN_TOKENS`.

| Endpoint                                | Purpose |
| --------------------------------------- | ------- |
| `GET  /health`                          | Liveness |
| `GET  /servers`                         | Active servers |
| `GET  /servers/{id}/shops`              | Shops on server |
| `GET  /shops/{id}/prices`               | Current prices in a shop |
| `GET  /search?q=&server_id=&…`          | Search items across shops + servers |
| `GET  /compare/{item_id}?currency=cash` | Per-server comparison for one item |
| `GET  /favorites`                       | Current user's favorites |
| `POST /favorites`                       | Add / update favorite |
| `DELETE /favorites/{item_id}`           | Remove favorite |
| `POST /admin/prices`                    | Manual price entry / scraper push |
| `POST /admin/seed`                      | Re-seed demo data |

Full schema via Swagger UI at `/docs`.

## Data sources — assumptions & TODOs

Majestic RP does not publish an official price API, so **every** concrete
assumption this repo makes about Majestic RP data is listed here so a
maintainer can correct them:

- **Server list** — the demo seed uses the eight servers currently listed on
  the monitoring bar of https://fletcher-wiki.com/ (Orlando, Portland,
  Phoenix, Denver, Seattle, Detroit, San Francisco, Los Angeles). See
  `backend/app/seed.py:SEED_SERVERS`.
- **Shop catalogue** — the 9 categories in
  `backend/app/seed.py:SHOP_BLUEPRINT` cover the publicly-discussed in-game
  vendors; extend / rename as confirmed.
- **Item prices** — the numbers in `backend/app/seed.py:BASE_PRICES` are
  *plausible-but-fictional*; they exist so the app is immediately demoable.
  **Do not present them as real prices.**
- **Scraping sources** — `scraper/scraper/sources/` currently ships two
  registered sources: a `stub` returning zero rows, and a `fletcher_wiki`
  source that is intentionally a stub because the wiki does not publish
  per-shop prices (see `scraper/scraper/sources/fletcher_wiki.py` for the
  full investigation notes and a playbook for scraping the catalogue via
  Playwright if a maintainer wants items + server data, not prices).
- **Real price source** — not shipped. Majestic RP doesn't publish prices
  publicly; the app is designed so admins / trusted volunteers push prices
  via `POST /admin/prices` (Bearer token) either by hand or from whatever
  private source they have. Alternatively the frontend can grow an admin
  panel that calls the same endpoint.

Contributions that replace the seed data with actual Majestic RP prices are
welcome — the schema is designed to be populated manually via
`POST /admin/prices` whenever no automatic scraper is available.

## Tests

- `backend/tests/test_auth.py` — HMAC verification (valid, tampered, wrong
  token, expired, empty, missing hash).
- `backend/tests/test_compare.py` — price-comparison: empty, basic min/max +
  diff, ties, divide-by-zero on free items, single row.

Run: `cd backend && pytest -q`.

## CI

`.github/workflows/ci.yml` runs on every push + PR:

- Backend: `ruff` + `mypy` + `pytest`
- Bot + scraper: `ruff`
- Frontend: `eslint` + `tsc -b --noEmit` + `vite build`

## Deployment pointers

- **Frontend**: any static host that can serve over HTTPS. Vercel, Netlify,
  Cloudflare Pages, or the bundled `nginx` image all work.
- **Backend**: Fly.io, Railway, or a Dokku / bare `docker-compose` box. Point
  `DATABASE_URL` at a managed Postgres (Fly.io Postgres, Neon, Supabase).
- **Bot**: deploy anywhere with outbound HTTPS to `api.telegram.org`. Long
  polling works out of the box; switch to webhooks for zero-wait delivery
  once you have a stable `WEBAPP_URL`.
- **Scraper**: runs next to the backend; only needs `API_BASE_URL` +
  `ADMIN_TOKEN` so it can `POST /admin/prices`.

## Accessibility & perf

- Semantic HTML (`<nav>`, `<header>`, `<main>`, `<table>` for compare).
- Sufficient contrast: Telegram theme vars → Tailwind CSS custom properties.
- Cold-start: JS bundle ~74 KB gzipped; Vite code-split per route when you
  grow further.
- Offline-first cache via `localStorage`.

## Security notes

- No secrets in the repo. Everything lives in `.env` / host env vars.
- `initData` is verified on every authenticated request; rejected requests
  return 401 so the frontend can surface auth errors.
- `/admin/*` is gated by a shared-secret token — rotate it (`ADMIN_TOKENS`
  accepts a comma-separated list to enable rotation without downtime).

## Out of scope (explicitly)

- Any interaction with the Majestic RP game client.
- Player stats / character info / anything that requires a private Majestic
  RP API.
- Buying or selling in-game items.
