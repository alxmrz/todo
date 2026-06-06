import tkinter as tk

from src.application.todo_service import TodoService
from src.presentation.detail_panel import DetailPanel
from src.presentation.event_bus import EventBus
from src.presentation.kanban_board import KanbanBoard
from src.presentation.top_bar import TopBar


class TodoApp:
    def __init__(self, service: TodoService) -> None:
        self._service = service

        self._root = tk.Tk()
        self._root.title("Todo List")
        self._root.geometry("900x600")

        self._root.grid_rowconfigure(1, weight=1)
        self._root.grid_columnconfigure(0, weight=1)

        bus = EventBus()

        TopBar(self._root, bus).grid(row=0, column=0, sticky=tk.EW)

        self._detail = DetailPanel(self._root, service, bus)

        self._kanban = KanbanBoard(self._root, service, bus,
                                   on_card_click=self._detail.show)
        self._kanban.grid(row=1, column=0, sticky=tk.NSEW, padx=10, pady=5)

    def run(self) -> None:
        self._root.mainloop()
