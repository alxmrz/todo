import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

from src.application.todo_service import TodoService, validate_date
from src.domain.constants import DATE_FORMAT, DATE_MASK, PRIORITIES, PRIORITY_COLORS, PRIORITY_MEDIUM, STATUSES, STATUS_BACKLOG
from src.domain.task import Task
from src.presentation.comment_widget import CommentWidget
from src.presentation.event_bus import EventBus
from src.presentation.events import AddTaskRequested, TaskAdded, TaskDeleted, TaskUpdated


class DetailPanel(ttk.Frame):
    def __init__(
        self,
        parent: tk.Widget,
        service: TodoService,
        bus: EventBus,
    ) -> None:
        super().__init__(parent, padding=10, relief="sunken", borderwidth=1)
        self._service = service
        self._bus = bus
        self._current_task_id: str | None = None

        self._bus.on(AddTaskRequested, self._on_add_task_requested)
        self._build()

    def show(self, task: Task) -> None:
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
        self.grid(row=2, column=0, sticky=tk.EW, padx=10, pady=(0, 10))
        self._comment_widget.load_comments(self._service.get_comments(task.task_id))

    def show_add(self) -> None:
        self._current_task_id = None
        self._entry_title.delete(0, tk.END)
        self._desc_text.delete("1.0", tk.END)
        self._var_date.set(datetime.now().strftime(DATE_FORMAT))
        self._var_status.set(STATUS_BACKLOG)
        self._var_priority.set(PRIORITY_MEDIUM)

        self._btn_save.configure(text="Добавить")
        self._btn_delete.configure(state="disabled")
        self.grid(row=2, column=0, sticky=tk.EW, padx=10, pady=(0, 10))
        self._entry_title.focus()
        self._comment_widget.load_comments([])

    def hide(self) -> None:
        self.grid_remove()
        self._current_task_id = None
        self._comment_widget.load_comments([])

    def _on_add_task_requested(self, event: AddTaskRequested) -> None:
        self.show_add()

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=0)
        self.grid_rowconfigure(0, weight=1)

        main = ttk.Frame(self)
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

        ttk.Separator(self, orient=tk.VERTICAL).grid(
            row=0, column=1, sticky=tk.NS, padx=5
        )

        meta = ttk.Frame(self)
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

        btn_close = ttk.Button(meta, text="Закрыть", command=self.hide)
        btn_close.grid(row=8, column=0, sticky=tk.EW)

        self._comment_widget = CommentWidget(
            self,
            on_add=self._on_comment_add,
            on_update=self._on_comment_update,
            on_delete=self._on_comment_delete,
        )
        self._comment_widget.grid(row=1, column=0, columnspan=3, sticky=tk.EW, pady=(10, 0))

    def _setup_date_mask(self) -> None:
        DATE_MASK_DIGIT_POS: list[int] = [0, 1, 3, 4, 6, 7, 8, 9]

        def validate_date_key(char: str, action: str) -> bool:
            if action == "0":
                return True
            return char.isdigit()

        vcmd = self.winfo_toplevel().register(validate_date_key)
        self._entry_date.configure(validate="key", validatecommand=(vcmd, "%S", "%d"))

        def format_date(*args: str) -> None:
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

        def on_focus_in(event: tk.Event) -> None:
            text = self._var_date.get()
            for i, ch in enumerate(text):
                if ch == "_":
                    event.widget.icursor(i)
                    break

        self._entry_date.bind("<FocusIn>", on_focus_in)

    def _update_priority_color(self, *args: str) -> None:
        color = PRIORITY_COLORS.get(self._var_priority.get(), "#ffffff")
        self._priority_style.configure("Priority.TMenubutton", background=color)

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
            task = self._service.add_task(title, desc, date, status, priority)
            msg = "Задача добавлена"
            self._bus.emit(TaskAdded(task=task))
        else:
            task = self._service.update_task(self._current_task_id, title, desc, date, status, priority)
            msg = "Задача сохранена"
            self._bus.emit(TaskUpdated(task=task))

        self.hide()
        messagebox.showinfo("Готово", msg)

    def _delete_task(self) -> None:
        if self._current_task_id is None:
            return
        confirm = messagebox.askyesno("Подтверждение", "Удалить задачу?")
        if not confirm:
            return
        task_id = self._current_task_id
        self._service.delete_task(task_id)
        self.hide()
        self._bus.emit(TaskDeleted(task_id=task_id))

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
