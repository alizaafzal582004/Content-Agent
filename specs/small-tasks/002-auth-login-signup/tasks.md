# Tasks — 002 Auth signup + login

- [ ] T1 Add deps: `email-validator` (main), `aiosqlite` (dev) — pinned, `uv sync`
- [ ] T2 Settings: `jwt_secret`, `jwt_algorithm`, `access_token_expire_minutes`, `cookie_secure`; add keys to `.env`
- [ ] T3 `db_models.py`: `User` SQLModel table
- [ ] T4 `request_models.py` (`SignupRequest`, `LoginRequest`) + `response_models.py` (`UserResponse`)
- [ ] T5 [P] helpers: `security.py` (argon2 hash/verify/needs_rehash), `tokens.py` (create/decode JWT), `cookies.py` (set access cookie)
- [ ] T6 services: `get_user.py` (by email), `create_user.py` (+ `EmailAlreadyRegistered`), `authenticate_user.py`
- [ ] T7 controller: `signup`, `login`
- [ ] T8 routes: `POST /auth/signup`, `POST /auth/login`
- [ ] T9 Alembic migration `create_users`; run `alembic upgrade head`
- [ ] T10 Tests: sqlite session override fixture; helpers unit tests; signup/login API tests
- [ ] T11 Auto loop: test → review → fix → test
- [ ] T12 Update docs/context (conventions, progress, context module status)
