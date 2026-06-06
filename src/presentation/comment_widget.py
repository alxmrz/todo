import tkinter as tk
from collections.abc import Callable
from datetime import datetime
from tkinter import ttk

from src.domain.comment import Comment
from src.domain.constants import DATETIME_FORMAT


def _format_dt(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime(DATETIME_FORMAT)
    except (ValueError, TypeError):
        return iso_str


class CommentWidget(ttk.Frame):
    def __init__(
        self,
        parent: ttk.Frame,
        on_add: Callable[[str], None],
        on_update: Callable[[str, str], None],
        on_delete: Callable[[str], None],
    ) -> None:
        super().__init__(parent)
        self._on_add = on_add
        self._on_update = on_update
        self._on_delete = on_delete
        self._comments: list[Comment] = []
        self._editing_comment_id: str | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        header = ttk.Label(self, text="Комментарии", font=("", 10, "bold"))
        header.grid(row=0, column=0, sticky=tk.W, pady=(0, 4))

        list_frame = ttk.Frame(self)
        list_frame.grid(row=1, column=0, sticky=tk.NSEW)
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self._canvas = tk.Canvas(list_frame, height=100, highlightthickness=0)
        v_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=v_scroll.set)

        self._canvas.grid(row=0, column=0, sticky=tk.NSEW)
        v_scroll.grid(row=0, column=1, sticky=tk.NS)

        self._inner = ttk.Frame(self._canvas)
        self._inner.grid_columnconfigure(0, weight=1)
        self._inner_id = self._canvas.create_window((0, 0), window=self._inner, anchor=tk.NW)

        self._inner.bind("<Configure>", self._on_inner_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)

        input_frame = ttk.Frame(self)
        input_frame.grid(row=2, column=0, sticky=tk.EW, pady=(6, 0))
        input_frame.grid_columnconfigure(0, weight=1)

        self._entry = ttk.Entry(input_frame)
        self._entry.grid(row=0, column=0, sticky=tk.EW, padx=(0, 6))
        self._entry.bind("<Return>", lambda e: self._on_submit())

        self._btn_submit = ttk.Button(input_frame, text="Добавить", command=self._on_submit)
        self._btn_submit.grid(row=0, column=1)

        self._btn_cancel = ttk.Button(input_frame, text="Отмена", command=self._cancel_edit)
        self._btn_cancel_placed = False

    def load_comments(self, comments: list[Comment]) -> None:
        self._comments = comments
        self._editing_comment_id = None
        self._refresh()

    def _refresh(self) -> None:
        for w in self._inner.winfo_children():
            w.destroy()

        for comment in self._comments:
            self._create_comment_row(self._inner, comment)

        self._update_submit_button()

    def _create_comment_row(self, parent: ttk.Frame, comment: Comment) -> None:
        row = ttk.Frame(parent)
        row.grid_columnconfigure(0, weight=1)
        row.pack(fill=tk.X, pady=(0, 4))

        text_lbl = ttk.Label(row, text=comment.text, wraplength=350, anchor=tk.W)
        text_lbl.grid(row=0, column=0, sticky=tk.W)

        meta_text = _format_dt(comment.created_at)
        if comment.edited_at:
            meta_text += f" (ред. {_format_dt(comment.edited_at)})"
        meta_lbl = ttk.Label(row, text=meta_text, foreground="gray", font=("", 8))
        meta_lbl.grid(row=1, column=0, sticky=tk.W)

        btn_edit = ttk.Button(row, text="✎", width=3, command=lambda c=comment: self._edit_comment(c))
        btn_edit.grid(row=0, column=1, rowspan=2, padx=(4, 1))

        btn_delete = ttk.Button(row, text="✕", width=3, command=lambda c=comment: self._on_delete(c.comment_id))
        btn_delete.grid(row=0, column=2, rowspan=2, padx=(1, 0))

    def _edit_comment(self, comment: Comment) -> None:
        self._editing_comment_id = comment.comment_id
        self._entry.delete(0, tk.END)
        self._entry.insert(0, comment.text)
        self._entry.focus()
        self._update_submit_button()

    def _cancel_edit(self) -> None:
        self._editing_comment_id = None
        self._entry.delete(0, tk.END)
        self._update_submit_button()

    def _on_submit(self) -> None:
        text = self._entry.get().strip()
        if not text:
            return
        if self._editing_comment_id:
            self._on_update(self._editing_comment_id, text)
        else:
            self._on_add(text)
        self._editing_comment_id = None
        self._entry.delete(0, tk.END)
        self._update_submit_button()

    def _update_submit_button(self) -> None:
        if self._editing_comment_id:
            self._btn_submit.configure(text="Сохранить")
            if not self._btn_cancel_placed:
                self._btn_cancel.grid(row=0, column=2, padx=(6, 0))
                self._btn_cancel_placed = True
        else:
            self._btn_submit.configure(text="Добавить")
            if self._btn_cancel_placed:
                self._btn_cancel.grid_remove()
                self._btn_cancel_placed = False

    def _on_inner_configure(self, event: tk.Event) -> None:
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self._canvas.itemconfig(self._inner_id, width=event.width)
