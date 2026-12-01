# Task: Auth — signup + login APIs

## Goal
Let a user create an account and log in. Both endpoints set a single httpOnly JWT access cookie.

## Requirements
- **User table** (`users`): `id` (int PK), `email` (unique, indexed, stored lowercased, max 255), `password_hash`, `created_at`, `updated_at`
- **POST `/auth/signup`**: body `{email, password}`
  - Validate the email with `EmailStr` and require a password of 8–128 chars
  - Email already used → `409 {"detail": "Email already registered"}`
  - Hash the password with **argon2** (argon2-cffi)
  - `201` + `{id, email, created_at}`, and set the access cookie (auto-login)
- **POST `/auth/login`**: body `{email, password}`
  - Unknown email or wrong password → `401 {"detail": "Invalid email or password"}`. The same message for both cases so emails can't be enumerated. Unknown emails still run a dummy hash verify so timing doesn't leak either.
  - Old hash parameters → rehash on login (argon2 `check_needs_rehash`)
  - `200` + `{id, email, created_at}`, and set the access cookie
- **JWT** (PyJWT, HS256): claims `sub` (user id as str), `iat`, `exp`, `type="access"`
- **Cookie** `access_token`: `httpOnly`, `SameSite=Lax`, `Secure` from settings, `Path=/`, `Max-Age` = token TTL
- **Settings** (pydantic-settings, `.env`): `JWT_SECRET` (required in `.env`, dev default only for local), `JWT_ALGORITHM=HS256`, `ACCESS_TOKEN_EXPIRE_MINUTES=1440`, `COOKIE_SECURE=false`
- **Alembic migration** that creates `users`
- New packages: `email-validator` (for `EmailStr`), and `aiosqlite` (dev only, in-memory test DB)

## Out of scope
- Logout, `/auth/me`, refresh tokens, a current-user dependency, password reset, email verification, rate limiting
- Frontend screens and `proxy.ts`

## Flow (Mermaid)
```mermaid
sequenceDiagram
  participant C as Client
  participant R as routes
  participant Ct as controller
  participant S as services
  participant DB as MySQL
  C->>R: POST /auth/signup {email,password}
  R->>Ct: signup(body, session, response)
  Ct->>S: create_user
  S->>DB: SELECT by email / INSERT
  S-->>Ct: User | EmailTaken → 409
  Ct->>Ct: create_access_token + set cookie
  Ct-->>C: 201 user + Set-Cookie access_token
  C->>R: POST /auth/login
  R->>Ct: login
  Ct->>S: authenticate_user (argon2 verify)
  S-->>Ct: User | None → 401
  Ct-->>C: 200 user + Set-Cookie access_token
```

## Acceptance Criteria
- Signup → 201, user row exists, password stored hashed, `access_token` cookie is httpOnly and its JWT decodes to the user id
- Duplicate email (case-insensitive) → 409
- Invalid email or a short password → 422
- Login with correct creds → 200 + cookie; wrong password or unknown email → 401 with the identical message
- The response never includes `password_hash`
- `uv run pytest` and `uv run ruff check .` pass; `alembic upgrade head` creates `users`
- Every file ≤ 350 lines

## Files to Change
- `backend/pyproject.toml`, `uv.lock`, `.env` (add JWT keys)
- `app/config/settings.py`
- `app/modules/auth/models/{db_models,request_models,response_models}.py`
- `app/modules/auth/helpers/{security,tokens,cookies}.py`
- `app/modules/auth/services/{create_user,get_user,authenticate_user}.py`
- `app/modules/auth/controllers/controller.py`, `routes/routes.py`
- `app/modules/auth/tests/` (+ `tests/conftest.py` for the sqlite session override)
- `migrations/versions/<rev>_create_users.py`
- `docs/context/*`
