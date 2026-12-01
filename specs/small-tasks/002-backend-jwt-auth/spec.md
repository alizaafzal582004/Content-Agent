# Task: Backend JWT auth

## Goal
Email + password auth in the `auth` module issuing **JWT Bearer access tokens** (no cookies). Backend only.

## Requirements
- `users` table (SQLModel `User`): `id` (int PK), `email` (unique, indexed, stored lowercase), `hashed_password`, `full_name` (nullable), `is_active` (default true), `created_at`, `updated_at`
- Passwords hashed with **argon2-cffi**; plain passwords never stored or returned
- JWT via **PyJWT**, HS256, secret `JWT_SECRET_KEY` (env, required outside tests), expiry `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` (default 10080 = **7 days**; no refresh token); claims: `sub` (user id), `iat`, `exp`, `type="access"`
- Endpoints:
  | Method | Path | Body | Success | Errors |
  |--------|------|------|---------|--------|
  | POST | `/auth/register` | `{email, password, full_name?}` | 201 `UserResponse` | 409 email taken, 422 invalid |
  | POST | `/auth/login` | `{email, password}` | 200 `{access_token, token_type:"bearer", expires_in}` | 401 bad credentials / inactive |
  | GET | `/auth/me` | — (Bearer) | 200 `UserResponse` | 401 missing/invalid/expired token |
- Password rules: 8–128 chars; email validated (`EmailStr`)
- `get_current_user` dependency (HTTPBearer) reusable by future modules; Swagger "Authorize" works
- Alembic migration creating `users`
- Call chain: routes → controller → services (`create_user.py`, `get_user.py`, `login_user.py`) → models; helpers: `passwords.py`, `tokens.py` (not `jwt.py` — avoids shadowing PyJWT), `dependencies.py`

## Flow (Mermaid)
```mermaid
sequenceDiagram
  participant C as Client
  participant R as /auth routes
  participant S as services
  participant DB as MySQL
  C->>R: POST /auth/register
  R->>S: create_user (argon2 hash)
  S->>DB: INSERT users
  R-->>C: 201 UserResponse
  C->>R: POST /auth/login
  R->>S: login_user (verify hash)
  S-->>R: JWT (sub=user id)
  R-->>C: {access_token, token_type, expires_in}
  C->>R: GET /auth/me + Authorization: Bearer
  R->>R: get_current_user (decode JWT, load user)
  R-->>C: UserResponse
```

## Acceptance Criteria
- All endpoints behave per table above
- Tests (pytest, in-memory SQLite via `aiosqlite` overriding `get_session` — never hits real MySQL): register ok / duplicate / invalid; login ok / wrong password / unknown email / inactive; me ok / no token / bad token / expired token / deleted user; password + JWT helpers unit tests
- `ruff check` clean; all files ≤ 350 lines
- Migration applies on MySQL (`alembic upgrade head`)

## Out of scope
- Refresh tokens, logout/blacklist, password reset, email verification, roles
- Any frontend change

## Files to Change
- `backend/app/modules/auth/**` (models, services, helpers, controller, routes, tests)
- `backend/app/config/settings.py`, `backend/.env.example`, `backend/pyproject.toml` (+ `email-validator`, dev `aiosqlite`)
- `backend/migrations/versions/<rev>_create_users_table.py`
- `backend/tests/conftest.py`
