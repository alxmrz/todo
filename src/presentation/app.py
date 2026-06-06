import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

from src.application.todo_service import TodoService, validate_date
from src.domain.constants import DATE_FORMAT, DATE_MASK, PRIORITIES, PRIORITY_COLORS, PRIORITY_MEDIUM, STATUSES, STATUS_BACKLOG
from src.domain.task import Task
from src.presentation.comment_widget import CommentWidget


class TodoApp:
    def __init__(self, service: TodoService) -> None:
        self._service = service
        self._current_task_id: str | None = None

        self._root = tk.Tk()
        self._root.title("Todo List")
        self._root.geometry("900x600")

        self._root.grid_rowconfigure(1, weight=1)
        self._root.grid_columnconfigure(0, weight=1)

        self._drag_task: Task | None = None
        self._drag_start_x: int = 0
        self._drag_start_y: int = 0
        self._drag_ghost: tk.Toplevel | None = None
        self._column_wrappers: dict[str, tk.Frame] = {}
        self._highlighted_column: str | None = None

        self._build_top_bar()
        self._build_kanban_board()
        self._build_detail_panel()
        self._hide_detail()

    def run(self) -> None:
        self._root.mainloop()

    # ── Top bar ──────────────────────────────────────────

    def _build_top_bar(self) -> None:
        bar = ttk.Frame(self._root, padding=(10, 10, 10, 0))
        bar.grid(row=0, column=0, sticky=tk.EW)

        self._btn_add = ttk.Button(bar, text="➕ Добавить задачу", command=self._add_task)
        self._btn_add.pack(side=tk.LEFT)

    # ── Kanban board ─────────────────────────────────────

    def _build_kanban_board(self) -> None:
        container = ttk.Frame(self._root)
        container.grid(row=1, column=0, sticky=tk.NSEW, padx=10, pady=5)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self._kanban_canvas = tk.Canvas(container, highlightthickness=0)
        v_scroll = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self._kanban_canvas.yview)
        h_scroll = ttk.Scrollbar(container, orient=tk.HORIZONTAL, command=self._kanban_canvas.xview)
        self._kanban_canvas.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)

        self._kanban_canvas.grid(row=0, column=0, sticky=tk.NSEW)
        v_scroll.grid(row=0, column=1, sticky=tk.NS)
        h_scroll.grid(row=1, column=0, sticky=tk.EW)

        self._columns_frame = ttk.Frame(self._kanban_canvas)
        self._kanban_window = self._kanban_canvas.create_window(
            (0, 0), window=self._columns_frame, anchor=tk.NW
        )

        self._columns_frame.bind("<Configure>", self._on_columns_frame_configure)
        self._kanban_canvas.bind("<Configure>", self._on_canvas_configure)
        self._kanban_canvas.bind("<Button-4>", lambda e: self._kanban_canvas.yview_scroll(-3, "units"))
        self._kanban_canvas.bind("<Button-5>", lambda e: self._kanban_canvas.yview_scroll(3, "units"))

        self._column_frames: dict[str, ttk.LabelFrame] = {}
        self._column_wrappers.clear()
        for i, status in enumerate(STATUSES):
            wrapper = tk.Frame(
                self._columns_frame,
                highlightbackground="#2196F3",
                highlightthickness=0,
                bd=0,
            )
            wrapper.grid(row=0, column=i, sticky=tk.NSEW, padx=(0, 5))
            self._columns_frame.grid_columnconfigure(i, weight=1, uniform="col")
            col = ttk.LabelFrame(wrapper, text=status, padding=5)
            col.pack(fill=tk.BOTH, expand=True)
            col.grid_columnconfigure(0, weight=1)
            self._column_frames[status] = col
            self._column_wrappers[status] = wrapper

        self._refresh_kanban()

    def _on_columns_frame_configure(self, event: tk.Event) -> None:
        self._kanban_canvas.configure(scrollregion=self._kanban_canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self._kanban_canvas.itemconfig(self._kanban_window, width=event.width)

    def _refresh_kanban(self) -> None:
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

    def _on_card_click(self, task: Task) -> None:
        self._show_detail(task)

    # ── Drag and drop ────────────────────────────────────

    def _on_drag_start(self, event: tk.Event, task: Task) -> None:
        self._drag_task = task
        self._drag_start_x = event.x_root
        self._drag_start_y = event.y_root

        ghost = tk.Toplevel(self._root)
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
            self._refresh_kanban()

    def _clear_highlight(self) -> None:
        if self._highlighted_column is not None:
            w = self._column_wrappers.get(self._highlighted_column)
            if w is not None:
                w.config(highlightthickness=0)
            self._highlighted_column = None

    def _determine_target_column(self, x_root: int, y_root: int) -> str | None:
        widget = self._root.winfo_containing(x_root, y_root)
        while widget is not None:
            for status, frame in self._column_frames.items():
                if widget is frame:
                    return status
            widget = widget.master
        return None

    # ── Detail panel ─────────────────────────────────────

    def _build_detail_panel(self) -> None:
        self._detail_frame = ttk.Frame(self._root, padding=10, relief="sunken", borderwidth=1)
        self._detail_frame.grid_columnconfigure(0, weight=1)
        self._detail_frame.grid_columnconfigure(1, weight=0)
        self._detail_frame.grid_columnconfigure(2, weight=0)
        self._detail_frame.grid_rowconfigure(0, weight=1)

        main = ttk.Frame(self._detail_frame)
        main.grid(row=0, column=0, sticky=tk.NSEW, padx=(0, 10))
        main.grid_columnconfigure(0, weight=1)

        ttk.Label(main, text="Заголовок", font=("", 10, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 2)
        )
        self._entry_title = ttk.Entry(main, font=("", 12))
        self._entry_title.grid(row=1, column=0, sticky=tk.EW, pady=(0, 8))

        ttk.Label(main, text="Описание").grid(row=2, column=0, sticky=tk.W, pady=(0, 2))
        self._desc_text = tk.Text(main, height=4, wrap=tk.WORD)
        self._desc_text.grid(row=3, column=0, sticky=tk.NSEW)
        main.grid_rowconfigure(3, weight=1)

        ttk.Separator(self._detail_frame, orient=tk.VERTICAL).grid(
            row=0, column=1, sticky=tk.NS, padx=5
        )

        meta = ttk.Frame(self._detail_frame)
        meta.grid(row=0, column=2, sticky=tk.N, padx=(10, 0))

        ttk.Label(meta, text="Статус").grid(row=0, column=0, sticky=tk.W, pady=(0, 2))
        self._var_status = tk.StringVar(value=STATUS_BACKLOG)
        self._status_menu = ttk.Menubutton(
            meta, textvariable=self._var_status, direction="below"
        )
        menu = tk.Menu(self._status_menu, tearoff=False)
        for s in STATUSES:
            menu.add_command(label=s, command=lambda val=s: self._var_status.set(val))
        self._status_menu.configure(menu=menu)
        self._status_menu.grid(row=1, column=0, sticky=tk.EW, pady=(0, 12))

        ttk.Label(meta, text="Приоритет").grid(row=2, column=0, sticky=tk.W, pady=(0, 2))
        self._var_priority = tk.StringVar(value=PRIORITY_MEDIUM)
        self._priority_style = ttk.Style()
        self._priority_style.configure(
            "Priority.TMenubutton",
            background=PRIORITY_COLORS[PRIORITY_MEDIUM],
        )
        self._priority_menu = ttk.Menubutton(
            meta, textvariable=self._var_priority, direction="below",
            style="Priority.TMenubutton",
        )
        priority_menu = tk.Menu(self._priority_menu, tearoff=False)
        for p in PRIORITIES:
            priority_menu.add_command(
                label=p,
                command=lambda val=p: self._var_priority.set(val),
                background=PRIORITY_COLORS.get(p, "#ffffff"),
            )
        self._priority_menu.configure(menu=priority_menu)
        self._priority_menu.grid(row=3, column=0, sticky=tk.EW, pady=(0, 12))
        self._var_priority.trace_add("write", self._update_priority_color)

        ttk.Label(meta, text="Дата выполнения").grid(row=4, column=0, sticky=tk.W, pady=(0, 2))
        self._var_date = tk.StringVar(value=DATE_MASK)
        self._entry_date = ttk.Entry(meta, textvariable=self._var_date, width=15)
        self._entry_date.grid(row=5, column=0, sticky=tk.W, pady=(0, 15))
        self._setup_date_mask()

        self._btn_save = ttk.Button(meta, text="Сохранить", command=self._save_detail)
        self._btn_save.grid(row=6, column=0, sticky=tk.EW, pady=(0, 5))

        self._btn_delete = ttk.Button(meta, text="Удалить", command=self._delete_task)
        self._btn_delete.grid(row=7, column=0, sticky=tk.EW, pady=(0, 5))

        btn_close = ttk.Button(meta, text="Закрыть", command=self._hide_detail)
        btn_close.grid(row=8, column=0, sticky=tk.EW)

        self._comment_widget = CommentWidget(
            self._detail_frame,
            on_add=self._on_comment_add,
            on_update=self._on_comment_update,
            on_delete=self._on_comment_delete,
        )
        self._comment_widget.grid(row=1, column=0, columnspan=3, sticky=tk.EW, pady=(10, 0))

    def _setup_date_mask(self) -> None:
        DATE_MASK_DIGIT_POS = [0, 1, 3, 4, 6, 7, 8, 9]

        def validate_date_key(char, action):
            if action == "0":
                return True
            return char.isdigit()

        vcmd = self._root.register(validate_date_key)
        self._entry_date.configure(validate="key", validatecommand=(vcmd, "%S", "%d"))

        def format_date(*_):
            raw = self._var_date.get()
            digits = "".join(c for c in raw if c.isdigit())
            digits = digits[:8].ljust(8, "_")
            formatted = f"{digits[0:2]}.{digits[2:4]}.{digits[4:8]}"
            if raw == formatted:
                return
            self._var_date.set(formatted)
            count = sum(1 for d in digits if d != "_")
            if count < 8:
                self._entry_date.icursor(DATE_MASK_DIGIT_POS[count])
            else:
                self._entry_date.icursor(tk.END)

        self._var_date.trace_add("write", format_date)

        def on_focus_in(event):
            text = self._var_date.get()
            for i, ch in enumerate(text):
                if ch == "_":
                    event.widget.icursor(i)
                    break

        self._entry_date.bind("<FocusIn>", on_focus_in)

    # ── Detail panel actions ─────────────────────────────

    def _show_detail(self, task: Task) -> None:
        self._current_task_id = task.task_id
        self._entry_title.delete(0, tk.END)
        self._entry_title.insert(0, task.title)
        self._desc_text.delete("1.0", tk.END)
        self._desc_text.insert("1.0", task.description)
        self._var_date.set(task.date if task.date else DATE_MASK)
        self._var_status.set(task.status)
        self._var_priority.set(task.priority)

        self._btn_save.configure(text="Сохранить")
        self._btn_delete.configure(state="normal")
        self._detail_frame.grid(row=2, column=0, sticky=tk.EW, padx=10, pady=(0, 10))
        self._comment_widget.load_comments(self._service.get_comments(task.task_id))

    def _update_priority_color(self, *_) -> None:
        color = PRIORITY_COLORS.get(self._var_priority.get(), "#ffffff")
        self._priority_style.configure("Priority.TMenubutton", background=color)

    def _hide_detail(self) -> None:
        self._detail_frame.grid_remove()
        self._current_task_id = None
        self._comment_widget.load_comments([])

    def _add_task(self) -> None:
        self._current_task_id = None
        self._entry_title.delete(0, tk.END)
        self._desc_text.delete("1.0", tk.END)
        self._var_date.set(datetime.now().strftime(DATE_FORMAT))
        self._var_status.set(STATUS_BACKLOG)
        self._var_priority.set(PRIORITY_MEDIUM)

        self._btn_save.configure(text="Добавить")
        self._btn_delete.configure(state="disabled")
        self._detail_frame.grid(row=2, column=0, sticky=tk.EW, padx=10, pady=(0, 10))
        self._entry_title.focus()
        self._comment_widget.load_comments([])

    def _save_detail(self) -> None:
        title = self._entry_title.get().strip()
        desc = self._desc_text.get("1.0", tk.END).strip()
        date = self._entry_date.get().strip()
        status = self._var_status.get()
        priority = self._var_priority.get()

        if not title:
            return

        if date and date.count("_") > 0:
            messagebox.showerror("Ошибка", "Заполните дату полностью или оставьте поле пустым.")
            return

        error = validate_date(date)
        if error:
            messagebox.showerror("Ошибка", error)
            return

        if self._current_task_id is None:
            self._service.add_task(title, desc, date, status, priority)
            msg = "Задача добавлена"
        else:
            self._service.update_task(self._current_task_id, title, desc, date, status, priority)
            msg = "Задача сохранена"

        self._hide_detail()
        self._refresh_kanban()
        messagebox.showinfo("Готово", msg)

    def _delete_task(self) -> None:
        if self._current_task_id is None:
            return
        confirm = messagebox.askyesno("Подтверждение", "Удалить задачу?")
        if not confirm:
            return
        self._service.delete_task(self._current_task_id)
        self._hide_detail()
        self._refresh_kanban()

    def _on_comment_add(self, text: str) -> None:
        if self._current_task_id is None:
            return
        self._service.add_comment(self._current_task_id, text)
        self._comment_widget.load_comments(self._service.get_comments(self._current_task_id))

    def _on_comment_update(self, comment_id: str, text: str) -> None:
        self._service.update_comment(comment_id, text)
        if self._current_task_id:
            self._comment_widget.load_comments(self._service.get_comments(self._current_task_id))

    def _on_comment_delete(self, comment_id: str) -> None:
        self._service.delete_comment(comment_id)
        if self._current_task_id:
            self._comment_widget.load_comments(self._service.get_comments(self._current_task_id))
