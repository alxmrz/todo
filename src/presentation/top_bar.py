import tkinter as tk
from tkinter import ttk

from src.presentation.event_bus import EventBus
from src.presentation.events import AddTaskRequested


class TopBar(ttk.Frame):
    def __init__(
        self,
        parent: tk.Widget,
        bus: EventBus,
    ) -> None:
        super().__init__(parent, padding=(10, 10, 10, 0))
        self._bus = bus
        self._build()

    def _build(self) -> None:
        btn = ttk.Button(self, text="➕ Добавить задачу", command=self._on_add_clicked)
        btn.pack(side=tk.LEFT)

    def _on_add_clicked(self) -> None:
        self._bus.emit(AddTaskRequested())
