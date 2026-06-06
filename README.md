# Todo List

Kanban board for task management with comments, drag-and-drop, and status filtering. GUI built with Tkinter.

## Tech Stack

- **Python 3** + **Tkinter** (standard library)
- **SQLite** — data storage
- **Unittest** — testing
- **Make** — run and test commands

## Architecture

Onion architecture: **domain** → **application** → **infrastructure** → **presentation**. Dependencies are injected via DI; GUI components communicate through an EventBus.

## Usage

```bash
make run     # launch the application
make test    # run tests
```
