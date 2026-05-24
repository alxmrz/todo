import tkinter as tk
from tkinter import ttk, messagebox

from src.application.todo_service import TodoService, validate_date
from src.domain.constants import DATE_MASK, STATUSES, STATUS_BACKLOG
from src.domain.task import Task


class TodoApp:
    def __init__(self, service: TodoService) -> None:
        self._service = service
        self._current_task_id: str | None = None
        self._form_visible = False
        self._current_status = STATUS_BACKLOG

        self._root = tk.Tk()
        self._root.title("Todo List")
        self._root.geometry("800x500")

        self._root.grid_columnconfigure(0, weight=0)
        self._root.grid_columnconfigure(1, weight=1)
        self._root.grid_rowconfigure(0, weight=1)

        self._build_list_pane()
        self._build_right_pane()

    def run(self) -> None:
        self._root.mainloop()

    def _build_list_pane(self) -> None:
        pane = ttk.Frame(self._root, padding=(10, 10, 0, 10))
        pane.grid(row=0, column=0, sticky=tk.NSEW)
        pane.grid_rowconfigure(0, weight=1)

        self._listbox = tk.Listbox(pane, width=25)
        self._listbox.grid(row=0, column=0, sticky=tk.NSEW)
        self._listbox.bind("<<ListboxSelect>>", self._on_task_select)
        self._refresh_listbox()

    def _build_right_pane(self) -> None:
        pane = ttk.Frame(self._root, padding=(10, 10, 10, 10))
        pane.grid(row=0, column=1, sticky=tk.NSEW)
        pane.grid_columnconfigure(0, weight=1)
        pane.grid_rowconfigure(2, weight=1)

        self._btn_toggle = ttk.Button(
            pane, text="➕ Добавить задачу", command=self._open_add_form
        )
        self._btn_toggle.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))

        self._build_form(pane)

    def _build_form(self, parent: ttk.Frame) -> None:
        self._form_frame = ttk.Frame(parent, padding=10)
        self._form_frame.grid(row=1, column=0, sticky=tk.EW)
        self._form_frame.grid_remove()
        self._form_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(self._form_frame, text="Заголовок").grid(row=0, column=0, sticky=tk.W, pady=2)
        self._entry_title = ttk.Entry(self._form_frame)
        self._entry_title.grid(row=0, column=1, sticky=tk.EW, pady=2, padx=(5, 0))

        ttk.Label(self._form_frame, text="Описание").grid(row=1, column=0, sticky=tk.W, pady=2)
        self._entry_desc = ttk.Entry(self._form_frame)
        self._entry_desc.grid(row=1, column=1, sticky=tk.EW, pady=2, padx=(5, 0))

        ttk.Label(self._form_frame, text="Дата выполнения").grid(row=2, column=0, sticky=tk.W, pady=2)
        self._var_date = tk.StringVar(value=DATE_MASK)
        self._entry_date = ttk.Entry(self._form_frame, textvariable=self._var_date)
        self._entry_date.grid(row=2, column=1, sticky=tk.EW, pady=2, padx=(5, 0))

        self._setup_date_mask()

        ttk.Label(self._form_frame, text="Статус").grid(row=3, column=0, sticky=tk.W, pady=2)
        self._build_status_dropdown()

        btn_frame = ttk.Frame(self._form_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=(10, 0))

        self._btn_submit = ttk.Button(btn_frame, text="Добавить", command=self._submit_form)
        self._btn_submit.pack(side=tk.LEFT, padx=(0, 10))

        btn_cancel = ttk.Button(btn_frame, text="Отмена", command=self._close_form)
        btn_cancel.pack(side=tk.LEFT)

    def _build_status_dropdown(self) -> None:
        self._var_status = tk.StringVar(value=STATUS_BACKLOG)
        self._status_menu = ttk.Menubutton(
            self._form_frame, textvariable=self._var_status, direction="below"
        )
        menu = tk.Menu(self._status_menu, tearoff=False)
        for s in STATUSES:
            menu.add_command(label=s, command=lambda val=s: self._var_status.set(val))
        self._status_menu.configure(menu=menu)
        self._status_menu.grid(row=3, column=1, sticky=tk.EW, pady=2, padx=(5, 0))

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

    def _show_form(self) -> None:
        if self._form_visible:
            return
        self._form_visible = True
        self._form_frame.grid()
        self._root.update_idletasks()
        self._entry_title.focus()
        self._btn_toggle.configure(text="✖ Закрыть")

    def _close_form(self) -> None:
        self._form_visible = False
        self._form_frame.grid_remove()
        self._listbox.selection_clear(0, tk.END)
        self._btn_toggle.configure(text="➕ Добавить задачу")

    def _reset_form(self) -> None:
        self._entry_title.delete(0, tk.END)
        self._entry_desc.delete(0, tk.END)
        self._var_date.set(DATE_MASK)
        self._var_status.set(STATUS_BACKLOG)

    def _open_add_form(self) -> None:
        if self._form_visible:
            self._close_form()
            return
        self._current_task_id = None
        self._reset_form()
        self._btn_submit.configure(text="Добавить")
        self._status_menu.configure(state="disabled")
        self._show_form()

    def _fill_edit_form(self, task: Task) -> None:
        self._entry_title.delete(0, tk.END)
        self._entry_title.insert(0, task.title)
        self._entry_desc.delete(0, tk.END)
        self._entry_desc.insert(0, task.description)
        self._var_date.set(task.date if task.date else DATE_MASK)
        self._var_status.set(task.status)
        self._btn_submit.configure(text="Сохранить")
        self._current_task_id = task.task_id
        self._status_menu.configure(state="normal")

    def _on_task_select(self, event=None) -> None:
        selection = self._listbox.curselection()
        if not selection:
            return
        idx = selection[0]
        tasks = self._service.get_all_tasks()
        if idx >= len(tasks):
            return
        self._fill_edit_form(tasks[idx])
        self._show_form()

    def _submit_form(self) -> None:
        title = self._entry_title.get().strip()
        desc = self._entry_desc.get().strip()
        date = self._entry_date.get().strip()
        status = self._var_status.get()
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
            self._service.add_task(title, desc, date, status)
            msg = "Задача добавлена"
        else:
            self._service.update_task(self._current_task_id, title, desc, date, status)
            msg = "Задача сохранена"

        self._reset_form()
        self._close_form()
        self._refresh_listbox()
        messagebox.showinfo("Готово", msg)

    def _refresh_listbox(self) -> None:
        self._listbox.delete(0, tk.END)
        for t in self._service.get_all_tasks():
            display = t.title
            if t.date:
                display += f"  [{t.date}]"
            if t.status:
                display += f"  ({t.status})"
            self._listbox.insert(tk.END, display)
