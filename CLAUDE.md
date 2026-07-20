# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

单票预测系统 — A FastAPI + SQLite app that computes Chinese 八字 (BaZi) pillars for dates and queries 12 dimensions of historical up/down statistics per A-share stock. Backend is Python, frontend is plain HTML + Tailwind + vanilla JS. No test suite in the repo.

## Common commands

```bash
# Install (editable) — pyproject.toml declares deps
pip install -e .

# First-time DB setup (creates tables + indexes in stocks.db)
python Scripts/init_database.py
python Scripts/add_users_table.py   # users table is separate
python Scripts/init_admin.py        # seeds zhaodaniu666 / zhaodaniu666

# Run — single FastAPI process serves API + HTML + /static on :8001
python start_all.py        # or: python start_backend.py

# Health / docs / pages
# http://localhost:8001/
# http://localhost:8001/danpiao
# http://localhost:8001/health
# http://localhost:8001/docs
```

`start_frontend.py` is a deprecated stub (the separate :8080 static server is gone). `UVICORN_WORKERS` env var enables multi-worker mode for `start_all.py`.

There are no tests, linters, or build steps configured.

## Architecture

### Process / network topology

Single FastAPI process on `:8001` serves everything: API routes (`/auth/*`, `/admin/*`, `/stocks/*`, `/bazi/*`, `/stats/*`, `/health`), HTML pages (`/`, `/login`, `/danpiao`, `/admin`), and `/static/*`. There is no separate frontend server — the historical `start_frontend.py` (port :8080 with an in-Python HTTP proxy to :8001) was removed because its single-threaded `TCPServer` plus per-request connection churn was the dominant source of latency. In production, put nginx in front of `:8001` (see `deploy/nginx.conf`) instead of running a second Python process.

### Layering

```
app/routers/  ← FastAPI endpoints (bazi, stocks, stats, auth, admin)
services/     ← orchestration (BaziService wraps DateParser + BaziCalculator)
core/         ← pure BaZi compute (BaziCalculator, dataclass models)
config/       ← constants, settings, jie_qi_data.json
database/     ← sqlite connection pool
```

Routers go through `services` for BaZi work but hit the DB directly via `from database.connection import get_db`. There is no ORM — raw `sqlite3` with `Row` factory.

### Database connection model

`database/connection.py` uses a **single shared `sqlite3.Connection`** with `check_same_thread=False`, initialized once at import time by `app/main.py` calling `init_connection_pool(DB_PATH)`. The init also applies critical PRAGMAs: `journal_mode=WAL` (read/write don't block each other), `synchronous=NORMAL`, 64 MB page cache, 256 MB mmap, `foreign_keys=ON`. The `get_db()` context manager returns that same connection when the pool is enabled and **does not commit on exit** in that mode — routers that mutate data must call `conn.commit()` themselves (see `admin.py` for examples). This is fine for the current workload but means writes from multiple routers can race; don't introduce long-running writes without revisiting it.

Memory mode: set `DB_MEMORY_MODE=true` to use `:memory:` (table setup is the caller's responsibility in that mode; WAL/mmap are skipped because `:memory:` doesn't support them).

### Statistics tables — dynamic SQL with allowlist

There are 12 statistic tables in four families (`day_stats`, `month_stats`, `year_stats`; plus `shuanghe_*`, `tianyi_*`, `changsheng_*` variants), all sharing the shape `(stock_code, <pillar_field>, total, up, down, flat, up_rate)` where `<pillar_field>` differs per table (`rizhi`, `yuezhi`, `nianzhi`, `shuanghe_rizhi`, …). `app/routers/stats.py` builds SQL with the table and field names interpolated as f-strings, so **all table/field names must come from `config/constants.py::get_table_and_field()`**, which validates against `ALLOWED_TABLES` / `ALLOWED_FIELDS`. Never inject user-supplied table/column names directly. Add new stat types by extending `STAT_TYPE_TO_TABLE`, `TABLE_MAP`, `FIELD_MAP`, and `STAT_TYPES` together — they must stay in sync.

The legacy compat routes in `stats.py` (`/stats/yuezhi/load/...`, `/stats/shuanghe/load/...`, etc.) all delegate to the canonical `/stats/{stat_type}/load/{file_name}` endpoint — keep that pattern when adding endpoints.

### BaZi calculation

`core/calculator.py` is the only place that computes pillars. Year and month pillars depend on 节气 (solar terms) loaded from `config/jie_qi_data.json` via `config/settings.py::load_jie_qi_data()`. `_find_jie_qi` looks up the containing solar-term interval by sorted scan, with a special case for January/February dates that fall before 立春 (which spill into the previous year's year pillar — see `_get_year_gan_zhi`). The day pillar uses an offset from a 1900-01-31 (甲辰) base date. Supported year range is hard-coded to 1900–2027 in `config/settings.py`.

### Auth

JWT (HS256) issued by `app/core/auth.py`, secret in `JWT_SECRET_KEY` env var (default has a placeholder — **must** be overridden in production). Tokens carry `sub` (user id), `username`, `role`. Routers protect endpoints with `Depends(get_current_user)` or `Depends(get_current_admin)` from `app/routers/auth.py`. All API routes are at their natural prefixes (`/auth/*`, `/admin/*`, etc.) — no `/api` prefix. Default seeded account from `Scripts/init_admin.py`: `admin` / `admin123` — change immediately on any real deployment. The frontend caches `GET /auth/me` in `sessionStorage` for 5 minutes (`static/js/auth.js`), so page reloads don't re-hit the endpoint within the TTL.

### Frontend

Static HTML in `frontend/` (`index.html`, `login.html`, `danpiao.html`, `admin.html`) loads Tailwind + Font Awesome + SheetJS from CDN. Shared JS in `static/js/` (`api-client.js`, `auth.js`). All API calls are same-origin (browser hits `:8001`, FastAPI serves both pages and API), so CORS is not on the hot path. `api-client.js` and `auth.js` are two separate fetch helpers — `auth.js`'s `apiFetch` is what most pages actually use; `api-client.js` exists as a richer alternative but is not consistently adopted. There is no bundler.

### Data import

The database is populated by migrating tables out of the legacy `stone_huice` project. See `DATA_MIGRATION.md` for the table list and the copy-paste migration script. `init_database.py` only creates schema + indexes; it never imports data.

## Environment

`.env` is loaded by `start_*.py` via `python-dotenv`. The example file is `.env.example`. Key vars: `DB_PATH`, `API_HOST`, `API_PORT`, `FRONTEND_PORT`, `ENV` (`development` opens CORS to `*`, `production` honors `CORS_ORIGINS`), `JWT_SECRET_KEY`, `JWT_EXPIRE_MINUTES`.

## Platform notes

Primary dev environment is Windows; the `Scripts/` directory uses a capital S (a Windows convention) — keep it that way to avoid breaking imports on Windows where the path is case-insensitive but is hard-coded in deploy scripts. Deployment is Ubuntu via `deploy.sh` + systemd units in `deploy/`. The bash shell in this environment uses Unix-style paths even on Windows.
