# Tasks — 002 Backend JWT auth

- [x] T1 Deps: email-validator; dev aiosqlite (pinned)
- [x] T2 Settings: JWT_SECRET_KEY, JWT_ALGORITHM, JWT_ACCESS_TOKEN_EXPIRE_MINUTES; .env.example
- [x] T3 models/db_models.py `User`; request_models.py; response_models.py
- [x] T4 helpers: passwords.py, tokens.py, dependencies.py (get_current_user)
- [x] T5 services: create_user.py, get_user.py, login_user.py
- [x] T6 controller.py + routes.py (register, login, me)
- [x] T7 Alembic migration: create users table
- [x] T8 Test fixtures (SQLite session override) + auth tests
- [x] T9 Test → review → test; ruff; alembic upgrade head
- [x] T10 Update context docs
