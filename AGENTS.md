# AGENTS.md

Python **todo-list** Tkinter GUI application.

## Entrypoint

- `main.py` — запускает Tkinter-окно (только инициализация БД и DI-сборка).

## Commands

- `make run` — запустить приложение.
- `make test` — запустить тесты.

## GUI framework

- **Tkinter** (stdlib — no extra dependencies).

## Architecture

- **Onion (луковая) архитектура** — код делится на слои: domain (сущности), application (use cases), infrastructure (БД, внешние сервисы), presentation (GUI).
- **DI (Dependency Injection)** — зависимости прокидываются через конструкторы/параметры, а не создаются внутри.

## Convention

- Keep `AGENTS.md` up to date as the repo grows.
- Prefer executable sources of truth (configs, CI, scripts) over prose.
- Remove guidance that becomes obvious or stale.
