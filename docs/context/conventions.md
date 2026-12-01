# Conventions

## Tech Decisions
- 2026-12-01 — Next.js App Router + Tailwind v4 + shadcn/ui for frontend
- 2026-12-01 — FastAPI backend, structure from `-setup-be`
- 2026-12-01 — MySQL database
- 2026-12-01 — HyperFrames for video composition/rendering
- 2026-12-01 — pytest for backend tests
- 2026-12-01 — Next.js 16 has breaking changes: read `frontend/node_modules/next/dist/docs/` before writing Next code (see `frontend/AGENTS.md`)
- 2026-12-02 — ORM: **SQLModel** (on MySQL), async via **asyncmy** driver (+ greenlet, + cryptography for MySQL 8 caching_sha2_password auth); URL `mysql+asyncmy://...`
- 2026-12-02 — Migrations: **Alembic**
- 2026-12-02 — Config: **pydantic-settings**
- 2026-12-02 — Video processing: **FFmpeg via subprocess** alongside HyperFrames
- 2026-12-02 — Auth: **PyJWT** (HS256, `JWT_SECRET_KEY` ≥32 chars, required) + **argon2-cffi**; access token only, **7-day** expiry, no refresh token
- 2026-12-02 — Backend testing: **pytest, pytest-asyncio, httpx** (async test client), **factory-boy**
- 2026-12-02 — Lint/format: **ruff**
- 2026-12-02 — Server data caching: **TanStack Query**
- 2026-12-02 — Editor/client state (timeline, selection, undo/redo): **Zustand**
- 2026-12-02 — ~~Sessions: httpOnly JWT cookies~~ → **superseded same day: JWT Bearer token (`Authorization: Bearer <token>`), no cookies**. Frontend `apiClient` still has `withCredentials: true` — update when frontend auth is built (Next 16: route guard file is `proxy.ts`, not `middleware.ts`)
- 2026-12-02 — Forms/validation: **react-hook-form + zod**
- 2026-12-02 — HTTP client: **axios** — one shared client with an auth interceptor
- 2026-12-02 — UI: **shadcn/ui** (style `base-nova`, Base UI primitives, lucide icons, `cn` package for class merging)
- 2026-12-02 — Frontend testing: **Vitest + React Testing Library + jsdom** (`npm test`)
- 2026-12-02 — All npm versions pinned exact (no `^`); `@types/node` tracks local Node major (24)

## Code Patterns
- Backend call chain: `app.py → routes → controllers → services → models` (helpers shared)
- One service file per operation: `create_*.py`, `get_*.py`, `update_*.py`, `delete_*.py`
- Frontend: thin pages, logic in `features/<area>/hooks/use*.ts`, UI in components (props in, callbacks out)
- Hard cap 350 lines per source file
- Backend deps managed with **uv** (`uv sync`, `uv run pytest`); versions pinned in `backend/pyproject.toml`
- DB session: inject `get_session` from `app/config/database.py` (one AsyncSession per request)
- New module's `db_models` must be imported in `backend/migrations/env.py` for Alembic autogenerate
- Tests: shared fixtures in `backend/conftest.py` (`engine`, `session`, `client` — in-memory SQLite via aiosqlite, overrides `get_session`; never hits MySQL); global tests in `backend/tests/`, module tests in `app/modules/<m>/tests/`; `asyncio_mode = auto`
- Protect an endpoint: add param `user: CurrentUser` (from `app.modules.auth.helpers.dependencies`); DB session param: `session: SessionDep`
- Services raise domain exceptions (e.g. `EmailAlreadyRegisteredError`); controllers map them to `HTTPException`
- Datetimes: always timezone-aware UTC (`datetime.now(UTC)`) — SQLModel's `UTCDateTime` rejects naive values
- Test data: factory-boy `Factory.build()` + `session.add` (async-safe), see `auth/tests/factories.py`
- Frontend layout (no `src/`): `app/` routes, `features/<area>/{components,hooks,queries}`, `lib/` shared, `components/ui/` shadcn primitives; alias `@/*` → `frontend/*`
- API calls only via `apiClient` (`lib/api/client.ts`); failures reject as `ApiError` {status, message, detail}
- Server data via TanStack Query hooks; `QueryProvider` wraps app in `app/layout.tsx`; 4xx never retried
- Frontend tests: `**/__tests__/*.test.ts(x)` next to the code
