# Task: Frontend packages setup

## Goal
Install and wire the agreed frontend packages so features can use them immediately.

## Requirements
- Initialize **shadcn/ui** (Tailwind v4, `components.json`, `lib/utils.ts`, theme tokens in `globals.css`)
- Install pinned: `@tanstack/react-query` (+ devtools), `zustand`, `react-hook-form`, `zod`, `@hookform/resolvers`, `axios`
- **TanStack Query:** `QueryClient` factory (`lib/query/query-client.ts`) + client `QueryProvider` wrapped in `app/layout.tsx`; devtools only in development
- **axios:** one shared client `lib/api/client.ts` — `baseURL` from `NEXT_PUBLIC_API_URL`, `withCredentials: true` (httpOnly cookie sessions), response interceptor normalizing errors into `ApiError`
- `.env.example` with `NEXT_PUBLIC_API_URL=http://localhost:8000`
- **Frontend tests:** Vitest + React Testing Library + jsdom (`npm test`)
- Folder skeleton: `features/` (feature code), `lib/`, `components/ui/` (shadcn)
- Update metadata title to project name

## Out of scope (no features beyond ask)
- `proxy.ts` route guard → added with the auth module (nothing to guard yet)
- Zustand stores → created with the editor feature (package installed only)
- Any pages / UI screens

## Flow (Mermaid)
```mermaid
flowchart LR
  layout[app/layout.tsx] --> QP[QueryProvider]
  QP --> pages[pages / feature screens]
  pages --> hooks[features/*/hooks + queries]
  hooks --> api[lib/api/client.ts axios]
  api -->|withCredentials, cookies| BE[FastAPI :8000]
```

## Acceptance Criteria
- `npm run build`, `npm run lint`, `npx tsc --noEmit`, `npm test` all pass
- Tests cover: QueryClient defaults, QueryProvider renders children, axios client config + error normalization
- All new files ≤ 250 lines; versions pinned (exact)

## Files to Change
- `frontend/package.json`, `package-lock.json`
- `frontend/app/layout.tsx`, `frontend/app/globals.css`
- new: `components.json`, `lib/utils.ts`, `lib/query/query-client.ts`, `lib/query/QueryProvider.tsx`, `lib/api/client.ts`, `lib/api/errors.ts`, `vitest.config.ts`, `vitest.setup.ts`, tests under `lib/**/__tests__/`, `.env.example`, `features/.gitkeep`
- `docs/context/conventions.md`, `docs/context/frontend.progress.md`
