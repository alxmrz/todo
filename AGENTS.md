# AGENTS.md

Python **todo-list** Tkinter GUI application.

## Project structure

```
src/
├── domain/          # Сущности, интерфейсы, константы
│   ├── task.py                      — Task (dataclass: task_id, title, description, date, status)
│   ├── task_repository_interface.py — TaskRepository (ABC: add/get_all/update c параметром status)
│   └── constants.py                 — DATE_FORMAT, DATE_MASK, STATUS_*, STATUSES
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

## Task status

У задачи есть поле `status`. По умолчанию — `"backlog"`. Возможные значения заданы в `constants.py` и перечислены в списке `STATUSES`.

При создании задачи статус всегда `backlog`. При редактировании можно выбрать любой из `STATUSES` через `Menubutton` в форме.

## Conventions

- **Обновлять `AGENTS.md` при каждом значимом изменении кода** — структура проекта, новые поля/сущности, ключевые детали реализации. Это обеспечивает актуальный контекст для последующих промптов.
- Prefer executable sources of truth (configs, CI, scripts) over prose.
- Remove guidance that becomes obvious or stale.
- Не затенять встроенные имена (`id`, `list`, `dict` и т.д.).