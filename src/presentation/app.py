import tkinter as tk
from tkinter import ttk, messagebox

from src.application.service import TodoService


class TodoApp:
    def __init__(self, service: TodoService) -> None:
        self._service = service
        self._root = tk.Tk()
        self._root.title("Todo List")
        self._root.geometry("600x400")

        self._tasks = service.get_all_tasks()
        self._build_form()
        self._build_listbox()

    def run(self) -> None:
        self._root.mainloop()

    def _build_form(self) -> None:
        frame_form = ttk.Frame(self._root, padding=10)
        frame_form.pack(fill=tk.X)

        ttk.Label(frame_form, text="Заголовок").grid(row=0, column=0, sticky=tk.W, pady=2)
        self._entry_title = ttk.Entry(frame_form, width=50)
        self._entry_title.grid(row=0, column=1, pady=2, padx=(5, 0))

        ttk.Label(frame_form, text="Описание").grid(row=1, column=0, sticky=tk.W, pady=2)
        self._entry_desc = ttk.Entry(frame_form, width=50)
        self._entry_desc.grid(row=1, column=1, pady=2, padx=(5, 0))

        ttk.Label(frame_form, text="Дата выполнения").grid(row=2, column=0, sticky=tk.W, pady=2)
        self._var_date = tk.StringVar(value="__.__.____")
        self._entry_date = ttk.Entry(frame_form, width=50, textvariable=self._var_date)
        self._entry_date.grid(row=2, column=1, pady=2, padx=(5, 0))

        self._setup_date_mask()

        btn_add = ttk.Button(frame_form, text="Добавить", command=self._add_task)
        btn_add.grid(row=3, column=0, columnspan=2, pady=(10, 0))

    def _setup_date_mask(self) -> None:
        DATE_MASK_DIGIT_POS = [0, 1, 3, 4, 6, 7, 8, 9]

        def validate_date_key(char, action):
            if action == "0":
                return True
            return char.isdigit()

        vcmd = self._root.register(validate_date_key)
        self._entry_date.configure(validate="key", validatecommand=(vcmd, "%S", "%d"))

        def format_date(*args):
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

    def _build_listbox(self) -> None:
        self._listbox = tk.Listbox(self._root, height=15)
        self._listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self._refresh_listbox()

    def _refresh_listbox(self) -> None:
        self._listbox.delete(0, tk.END)
        for t in self._tasks:
            display = t.title
            if t.date:
                display += f"  [{t.date}]"
            self._listbox.insert(tk.END, display)

    def _add_task(self) -> None:
        title = self._entry_title.get().strip()
        desc = self._entry_desc.get().strip()
        date = self._entry_date.get().strip()
        if not title:
            return
        if date and date.count("_") > 0:
            messagebox.showerror("Ошибка", "Заполните дату полностью или оставьте поле пустым.")
            return
        error = self._service.validate_date(date)
        if error:
            messagebox.showerror("Ошибка", error)
            return
        task = self._service.add_task(title, desc, date)
        self._tasks.append(task)
        self._entry_title.delete(0, tk.END)
        self._entry_desc.delete(0, tk.END)
        self._var_date.set("__.__.____")
        self._refresh_listbox()
