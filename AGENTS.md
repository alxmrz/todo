# AGENTS.md

Python **todo-list** Tkinter GUI application.

## Project structure

```
src/
├── domain/          # Сущности, интерфейсы, константы
│   ├── task.py                      — Task (dataclass)
│   ├── task_repository_interface.py — TaskRepository (ABC)
│   └── constants.py                 — DATE_FORMAT, DATE_MASK
├── application/     # Use cases
│   └── todo_service.py             — TodoService + validate_date
├── infrastructure/ # Внешние зависимости
│   ├── db.py                       — init_db, DB_PATH
│   └── sqlite/repository.py        — SqliteTaskRepository
└── presentation/   # GUI
    └── app.py                      — TodoApp (Tkinter)
tests/
├── domain/test_task.py
├── application/
│   ├── test_todo_service.py
│   └── test_validate_date.py
└── fakes/
    └── in_memory_repository.py     — InMemoryTaskRepository
```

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
- **1 файл = 1 класс** — исключение: модульные функции могут быть рядом с классом (напр. `validate_date` + `TodoService`).

## Testing

- Писать тесты для всего кода в слоях **domain** и **application**.
- Тесты организованы по слоям: `tests/domain/`, `tests/application/`.
- Для репозиториев использовать `InMemoryTaskRepository` из `tests/fakes/`.

## Conventions

- Keep `AGENTS.md` up to date as the repo grows.
- Prefer executable sources of truth (configs, CI, scripts) over prose.
- Remove guidance that becomes obvious or stale.
- Не затенять встроенные имена (`id`, `list`, `dict` и т.д.).