import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from src.application.todo_service import TodoService
from src.domain.constants import PRIORITY_COLORS, STATUSES
from src.domain.task import Task
from src.presentation.event_bus import EventBus
from src.presentation.events import TaskAdded, TaskDeleted, TaskUpdated


class KanbanBoard(ttk.Frame):
    def __init__(
        self,
        parent: tk.Widget,
        service: TodoService,
        bus: EventBus,
        *,
        on_card_click: Callable[[Task], None],
    ) -> None:
        super().__init__(parent)
        self._service = service
        self._bus = bus
        self._on_card_click = on_card_click

        self._drag_task: Task | None = None
        self._drag_start_x: int = 0
        self._drag_start_y: int = 0
        self._drag_ghost: tk.Toplevel | None = None
        self._column_wrappers: dict[str, tk.Frame] = {}
        self._highlighted_column: str | None = None

        self._bus.on(TaskAdded, self._on_task_added)
        self._bus.on(TaskUpdated, self._on_task_updated)
        self._bus.on(TaskDeleted, self._on_task_deleted)

        self._build()

    def refresh(self) -> None:
        for col_frame in self._column_frames.values():
            for w in col_frame.winfo_children():
                w.destroy()

        tasks = self._service.get_all_tasks()
        by_status: dict[str, list[Task]] = {s: [] for s in STATUSES}
        for t in tasks:
            by_status.setdefault(t.status, []).append(t)

        for status, task_list in by_status.items():
            col = self._column_frames.get(status)
            if col is None:
                continue
            for task in task_list:
                self._create_task_card(col, task)

    def _on_task_added(self, event: TaskAdded) -> None:
        self.refresh()

    def _on_task_updated(self, event: TaskUpdated) -> None:
        self.refresh()

    def _on_task_deleted(self, event: TaskDeleted) -> None:
        self.refresh()

    def _build(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        canvas = tk.Canvas(self, highlightthickness=0)
        v_scroll = ttk.Scrollbar(self, orient=tk.VERTICAL, command=canvas.yview)
        h_scroll = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=canvas.xview)
        canvas.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)

        canvas.grid(row=0, column=0, sticky=tk.NSEW)
        v_scroll.grid(row=0, column=1, sticky=tk.NS)
        h_scroll.grid(row=1, column=0, sticky=tk.EW)

        columns_frame = ttk.Frame(canvas)
        canvas_window = canvas.create_window(
            (0, 0), window=columns_frame, anchor=tk.NW
        )

        columns_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        canvas.bind("<Button-4>", lambda e: canvas.yview_scroll(-3, "units"))
        canvas.bind("<Button-5>", lambda e: canvas.yview_scroll(3, "units"))

        self._column_frames: dict[str, ttk.LabelFrame] = {}
        self._column_wrappers.clear()
        for i, status in enumerate(STATUSES):
            wrapper = tk.Frame(
                columns_frame,
                highlightbackground="#2196F3",
                highlightthickness=0,
                bd=0,
            )
            wrapper.grid(row=0, column=i, sticky=tk.NSEW, padx=(0, 5))
            columns_frame.grid_columnconfigure(i, weight=1, uniform="col")
            col = ttk.LabelFrame(wrapper, text=status, padding=5)
            col.pack(fill=tk.BOTH, expand=True)
            col.grid_columnconfigure(0, weight=1)
            self._column_frames[status] = col
            self._column_wrappers[status] = wrapper

        self.refresh()

    def _create_task_card(self, parent: ttk.Frame, task: Task) -> None:
        card = ttk.Frame(parent, relief="raised", borderwidth=1, padding=(5, 3))
        card.pack(fill=tk.X, pady=(0, 4))

        header = ttk.Frame(card)
        header.pack(fill=tk.X)

        priority_color = PRIORITY_COLORS.get(task.priority, "#ffffff")
        priority_lbl = tk.Label(
            header, text=task.priority, bg=priority_color,
            font=("", 7), padx=3, pady=1,
        )
        priority_lbl.pack(side=tk.RIGHT, padx=(4, 0))

        title_lbl = ttk.Label(header, text=task.title, wraplength=120)
        title_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        if task.date:
            date_lbl = ttk.Label(card, text=task.date, foreground="gray", font=("", 8))
            date_lbl.pack(anchor=tk.W)
            date_lbl.bind("<ButtonPress-1>", lambda e, t=task: self._on_drag_start(e, t))
            date_lbl.bind("<B1-Motion>", self._on_drag_motion)
            date_lbl.bind("<ButtonRelease-1>", self._on_drag_end)

        card.bind("<ButtonPress-1>", lambda e, t=task: self._on_drag_start(e, t))
        card.bind("<B1-Motion>", self._on_drag_motion)
        card.bind("<ButtonRelease-1>", self._on_drag_end)
        title_lbl.bind("<ButtonPress-1>", lambda e, t=task: self._on_drag_start(e, t))
        title_lbl.bind("<B1-Motion>", self._on_drag_motion)
        title_lbl.bind("<ButtonRelease-1>", self._on_drag_end)
        priority_lbl.bind("<ButtonPress-1>", lambda e, t=task: self._on_drag_start(e, t))
        priority_lbl.bind("<B1-Motion>", self._on_drag_motion)
        priority_lbl.bind("<ButtonRelease-1>", self._on_drag_end)

    def _on_drag_start(self, event: tk.Event, task: Task) -> None:
        self._drag_task = task
        self._drag_start_x = event.x_root
        self._drag_start_y = event.y_root

        ghost = tk.Toplevel(self)
        ghost.overrideredirect(True)
        ghost.attributes("-alpha", 0.7)
        ghost.attributes("-topmost", True)
        lbl = tk.Label(ghost, text=task.title, bg="#FFFFCC", relief="solid", borderwidth=1, padx=6, pady=3)
        lbl.pack()
        ghost.geometry(f"+{event.x_root + 10}+{event.y_root + 10}")
        self._drag_ghost = ghost

    def _on_drag_motion(self, event: tk.Event) -> None:
        if self._drag_ghost is not None:
            self._drag_ghost.geometry(f"+{event.x_root + 10}+{event.y_root + 10}")

        target = self._determine_target_column(event.x_root, event.y_root)
        if target != self._highlighted_column:
            if self._highlighted_column is not None:
                w = self._column_wrappers.get(self._highlighted_column)
                if w is not None:
                    w.config(highlightthickness=0)
            if target is not None:
                w = self._column_wrappers.get(target)
                if w is not None:
                    w.config(highlightthickness=3)
            self._highlighted_column = target

    def _on_drag_end(self, event: tk.Event) -> None:
        self._clear_highlight()

        if self._drag_ghost is not None:
            self._drag_ghost.destroy()
            self._drag_ghost = None

        task = self._drag_task
        self._drag_task = None

        if task is None:
            return

        dx = event.x_root - self._drag_start_x
        dy = event.y_root - self._drag_start_y

        if abs(dx) < 5 and abs(dy) < 5:
            self._on_card_click(task)
            return

        target = self._determine_target_column(event.x_root, event.y_root)
        if target is not None and target != task.status:
            self._service.update_task(
                task.task_id,
                task.title,
                task.description,
                task.date,
                target,
                task.priority,
            )
            self.refresh()

    def _clear_highlight(self) -> None:
        if self._highlighted_column is not None:
            w = self._column_wrappers.get(self._highlighted_column)
            if w is not None:
                w.config(highlightthickness=0)
            self._highlighted_column = None

    def _determine_target_column(self, x_root: int, y_root: int) -> str | None:
        widget = self.winfo_toplevel().winfo_containing(x_root, y_root)
        while widget is not None:
            for status, frame in self._column_frames.items():
                if widget is frame:
                    return status
            widget = widget.master
        return None
