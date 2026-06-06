# AGENTS.md

Python **todo-list** Tkinter GUI application.

## Project structure

```
src/
├── domain/          # Сущности, интерфейсы, константы
│   ├── comment.py                  — Comment (dataclass: comment_id, task_id, text, created_at, edited_at?)
│   ├── task.py                     — Task (dataclass: task_id, title, description, date, status, priority)
│   ├── task_repository_interface.py— TaskRepository (ABC + add_comment/get_comments/update_comment/delete_comment)
│   └── constants.py                — DATE_FORMAT, DATETIME_FORMAT, DATE_MASK, STATUS_*, STATUSES, PRIORITY_*, PRIORITIES, PRIORITY_COLORS
├── application/     # Use cases
│   └── todo_service.py            — TodoService + validate_date
├── infrastructure/ # Внешние зависимости
│   ├── db.py                      — init_db (tasks + comments tables), DB_PATH
│   └── sqlite/repository.py       — SqliteTaskRepository
└── presentation/   # GUI (компоненты: оркестратор + виджеты)
    ├── app.py                     — TodoApp (оркестратор, собирает компоненты)
    ├── top_bar.py                 — TopBar (кнопка «Добавить задачу»)
    ├── kanban_board.py            — KanbanBoard (колонки, карточки, DnD)
    ├── detail_panel.py            — DetailPanel (форма задачи, комментарии)
    ├── comment_widget.py          — CommentWidget (виджет списка/добавления комментариев)
    ├── event_bus.py               — EventBus (шина событий)
    └── events.py                  — типизированные события (AddTaskRequested, TaskAdded, TaskUpdated, TaskDeleted)
tests/
├── domain/
│   ├── test_task.py
│   └── test_comment.py
├── application/
│   ├── test_todo_service.py
│   ├── test_todo_service_comments.py
│   └── test_validate_date.py
└── fakes/
    └── in_memory_repository.py    — InMemoryTaskRepository
```

## Entrypoint

- `main.py` — запускает Tkinter-окно (только инициализация БД и DI-сборка).

## Commands

- `make run` — запустить приложение.
- `make test` — запустить тесты.

## GUI framework

- **Tkinter** (stdlib — no extra dependencies).

## Drag-and-drop

- Задачи можно перетаскивать между колонками Kanban-доски зажатием левой кнопки мыши.
- При перетаскивании показывается полупрозрачный ghost (Toplevel) с названием задачи.
- Если движение мыши < 5px, срабатывает обычный клик — открывается панель деталей.
- При отпускании над другой колонкой статус задачи обновляется через TodoService и доска перерисовывается.
- Во время перетаскивания колонка, над которой находится курсор, подсвечивается синей рамкой (`highlightthickness=3` на wrapper-`tk.Frame`).

## Interface: Kanban board with detail panel

- Основное окно — Kanban-доска: колонки по статусам (backlog, В работе, Требуется информация, В ожидании, Решена, Отменена).
- Задачи отображаются карточками внутри своих колонок.
- Клик по карточке открывает панель деталей внизу:
  - **Основной блок** (слева): заголовок (ttk.Entry, крупный шрифт) + описание (tk.Text, многострочный).
  - **Мета-блок** (справа): статус (ttk.Menubutton) + приоритет (ttk.Menubutton) + дата (ttk.Entry с маской ввода) + кнопки «Сохранить»/«Удалить»/«Закрыть».
  - **Блок комментариев** (под основным блоком, на всю ширину): список комментариев (Canvas + скролл) + поле ввода + кнопка «Добавить»/«Сохранить».
- При смене статуса и сохранении задача перемещается в соответствующую колонку.
- Панель деталей скрывается по кнопке «Закрыть» или после сохранения/удаления.

## Architecture

- **Onion (луковая) архитектура** — код делится на слои: domain (сущности), application (use cases), infrastructure (БД, внешние сервисы), presentation (GUI).
- **DI (Dependency Injection)** — зависимости прокидываются через конструкторы/параметры, а не создаются внутри.
- **1 файл = 1 класс** — исключение: модульные функции могут быть рядом с классом (напр. `validate_date` + `TodoService`).
- **EventBus (шина событий)** — компоненты presentation не знают друг о друге напрямую. Общаются через типизированные события (`EventBus` + классы-события в `events.py`). Компонент подписывается на события в своём `__init__` через `bus.on(TaskAdded, self._on_task_added)`. Обработчики именуются по шаблону `on_{event_name}`.

## Testing

- Писать тесты для всего кода в слоях **domain** и **application**.
- Тесты организованы по слоям: `tests/domain/`, `tests/application/`.
- Для репозиториев использовать `InMemoryTaskRepository` из `tests/fakes/`.

## Comments

У задачи может быть неограниченное количество комментариев. Комментарий хранит `comment_id`, `task_id`, `text`, `created_at` (ISO), `edited_at` (ISO или null).

CRUD комментариев реализован во всех слоях:
- `TaskRepository` — `add_comment` / `get_comments` / `update_comment` / `delete_comment`
- `SqliteTaskRepository` — таблица `comments` с `ON DELETE CASCADE` на `task_id`
- `InMemoryTaskRepository` — хранение в `self._comments`
- `TodoService` — прокси-методы к репозиторию

В GUI комментарии отображаются в `CommentWidget` под описанием. Время отображается в формате `DATETIME_FORMAT` (`%d.%m.%Y %H:%M`). При редактировании комментария обновляется `edited_at`.

## Task status

У задачи есть поле `status`. По умолчанию — `"backlog"`. Возможные значения заданы в `constants.py` и перечислены в списке `STATUSES`.

При создании задачи статус всегда `backlog`. При редактировании можно выбрать любой из `STATUSES` через `Menubutton` в форме.

## Task priority

У задачи есть поле `priority`. По умолчанию — `"Средний"`. Возможные значения заданы в `constants.py` (`PRIORITY_*`), перечислены в списке `PRIORITIES`.

Цвета приоритетов заданы в словаре `PRIORITY_COLORS`:
- `Низкий` — светло-синий (`#ADD8E6`)
- `Средний` — зелёный (`#90EE90`)
- `Высокий` — светло-жёлтый (`#FFFACD`)
- `Критический` — светло-красный (`#FFB6C1`)

Приоритет отображается цветным badge в карточке задачи (колонка Kanban) и выбирается через `ttk.Menubutton` в панели деталей. При создании задачи в поле даты подставляется текущая дата, приоритет — `Средний`.

## Conventions

- **Обновлять `AGENTS.md` при каждом значимом изменении кода** — структура проекта, новые поля/сущности, ключевые детали реализации. Это обеспечивает актуальный контекст для последующих промптов.
- Prefer executable sources of truth (configs, CI, scripts) over prose.
- Remove guidance that becomes obvious or stale.
- `PRAGMA foreign_keys = ON` включается в `main.py` и в `SqliteTaskRepository.__init__`.
- Не затенять встроенные имена (`id`, `list`, `dict` и т.д.).

## Commit convention

Используем **Conventional Commits**. Всегда указывать в сообщении тип коммита.

Типы для этого проекта:
- `feat:` — новая функциональность
- `fix:` — исправление бага
- `refactor:` — рефакторинг без изменения поведения
- `test:` — добавление/изменение тестов
- `docs:` — документация (включая AGENTS.md)
- `chore:` — обслуживание (зависимости, конфиги, CI и т.п.)

Пример: `feat: add task delete endpoint`