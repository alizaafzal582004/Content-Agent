## Active Tasks
| Slot | Agent | Trigger | Spec | Task | Status |
|------|-------|---------|------|------|--------|
| BE-1 | backend-engineer | -s | specs/small-tasks/002-auth-login-signup | Auth signup + login APIs | planning |
| BE-2 | — | — | — | — | idle |
| BE-3 | — | — | — | — | idle |

## Recent Changes
- 2026-12-01 — Project initialized (-init); backend empty, awaiting -setup-be
- 2026-12-02 — Backend packages decided: SQLModel, Alembic, pydantic-settings, FFmpeg, PyJWT+argon2, pytest stack, ruff
- 2026-12-02 — Backend scaffolded (-setup-be): FastAPI + SQLModel/asyncmy + Alembic (async) + pydantic-settings; auth module folder structure; /health; 10 pytest tests passing
- 2026-12-02 — Added cryptography dep (MySQL 8 auth); alembic upgrade head OK against remote DB (no migrations yet)
- 2026-12-02 — JWT auth (002): /auth/register, /auth/login, /auth/me; users table migration 11863d3aee9e applied to MySQL; 51 tests passing
