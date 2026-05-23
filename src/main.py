import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import db


def main() -> None:
    db.init_db()

    root = tk.Tk()
    root.title("Todo List")
    root.geometry("600x400")

    tasks: list[dict[str, str]] = db.get_all_tasks()

    frame_form = ttk.Frame(root, padding=10)
    frame_form.pack(fill=tk.X)

    ttk.Label(frame_form, text="Заголовок").grid(row=0, column=0, sticky=tk.W, pady=2)
    entry_title = ttk.Entry(frame_form, width=50)
    entry_title.grid(row=0, column=1, pady=2, padx=(5, 0))

    ttk.Label(frame_form, text="Описание").grid(row=1, column=0, sticky=tk.W, pady=2)
    entry_desc = ttk.Entry(frame_form, width=50)
    entry_desc.grid(row=1, column=1, pady=2, padx=(5, 0))

    ttk.Label(frame_form, text="Дата выполнения").grid(row=2, column=0, sticky=tk.W, pady=2)

    var_date = tk.StringVar(value="__.__.____")
    entry_date = ttk.Entry(frame_form, width=50, textvariable=var_date)
    entry_date.grid(row=2, column=1, pady=2, padx=(5, 0))

    DATE_MASK_DIGIT_POS = [0, 1, 3, 4, 6, 7, 8, 9]

    def validate_date_key(char, action):
        if action == "0":
            return True
        return char.isdigit()

    vcmd = root.register(validate_date_key)
    entry_date.configure(validate="key", validatecommand=(vcmd, "%S", "%d"))

    def format_date(*args):
        raw = var_date.get()
        digits = "".join(c for c in raw if c.isdigit())
        digits = digits[:8].ljust(8, "_")
        formatted = f"{digits[0:2]}.{digits[2:4]}.{digits[4:8]}"
        if raw == formatted:
            return
        var_date.set(formatted)
        count = sum(1 for d in digits if d != "_")
        if count < 8:
            entry_date.icursor(DATE_MASK_DIGIT_POS[count])
        else:
            entry_date.icursor(tk.END)

    var_date.trace_add("write", format_date)

    def on_focus_in(event):
        text = var_date.get()
        for i, ch in enumerate(text):
            if ch == "_":
                event.widget.icursor(i)
                break

    entry_date.bind("<FocusIn>", on_focus_in)

    listbox = tk.Listbox(root, height=15)
    listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def refresh_listbox() -> None:
        listbox.delete(0, tk.END)
        for t in tasks:
            display = t["title"]
            if t["date"]:
                display += f"  [{t['date']}]"
            listbox.insert(tk.END, display)

    refresh_listbox()

    def add_task() -> None:
        title = entry_title.get().strip()
        desc = entry_desc.get().strip()
        date = entry_date.get().strip()
        if not title:
            return
        if date and date.count("_") > 0:
            messagebox.showerror("Ошибка", "Заполните дату полностью или оставьте поле пустым.")
            return
        if date:
            try:
                datetime.strptime(date, "%d.%m.%Y")
            except ValueError:
                messagebox.showerror("Ошибка", "Неверная дата. Используйте формат ДД.ММ.ГГГГ.")
                return
        task = db.add_task(title, desc, date)
        tasks.append(task)
        entry_title.delete(0, tk.END)
        entry_desc.delete(0, tk.END)
        var_date.set("__.__.____")
        refresh_listbox()

    btn_add = ttk.Button(frame_form, text="Добавить", command=add_task)
    btn_add.grid(row=3, column=0, columnspan=2, pady=(10, 0))

    root.mainloop()


if __name__ == "__main__":
    main()
