# Project Context — Content Agent

## Overview
AI video editor: timeline-based **video editor** + **video clipper** (auto-cut long videos into short clips), built on **HyperFrames** (HTML-based video composition/rendering). More AI features planned.

## Stack
| Layer | Tech |
|-------|------|
| Frontend | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, shadcn/ui, TanStack Query, Zustand, react-hook-form + zod, axios |
| Backend | FastAPI (Python) — scaffolded via `-setup-be` |
| Database | MySQL + SQLModel (ORM) + Alembic (migrations) |
| Video | HyperFrames (composition/render), FFmpeg (processing) |
| AI provider | TBD (decide later) |
| Testing | pytest, pytest-asyncio, httpx, factory-boy (backend); Vitest + RTL (frontend) |
| Backend tooling | pydantic-settings, ruff, PyJWT + argon2-cffi (auth) |

## Folder Structure
```
Content_Agent/
├── frontend/          # Next.js app (root of frontend — no nested app folder)
├── backend/           # FastAPI app (uv, see -setup-be tree)
├── docs/context/      # agent context files
├── specs/             # speckit feature specs (NNN-feature/)
│   └── small-tasks/   # -s task specs
└── .cursor/.cursor/   # agents, rules, skills
```

## Users / Roles
None for now (no user management yet).

## Module Status
| Module | Area | Status |
|--------|------|--------|
| backend scaffold | backend | done |
| frontend foundation (packages, providers, API client) | frontend | done |
| auth (JWT bearer: register, login, me) | backend | done |
| video-editor | full-stack | planned |
| video-clipper | full-stack | planned |
| media/upload & storage | backend | planned |
| render jobs | backend | planned |
