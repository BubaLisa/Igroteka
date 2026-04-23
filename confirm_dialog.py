import tkinter as tk
from tkinter import ttk

class ConfirmQuitDialog(tk.Toplevel):
    def __init__(self, parent, quit_callback):
        super().__init__(parent)
        self.quit_callback = quit_callback
        self.title("Подтверждение выхода")
        self.geometry("300x120")
        self.resizable(False, False)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.cancel)

        ttk.Label(self, text="Вы действительно хотите выйти из Игротеки?",
                  wraplength=280).pack(pady=15)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Да, выйти", command=self.confirm).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Отмена", command=self.cancel).pack(side=tk.LEFT)

        self.bind('<Escape>', lambda e: self.cancel())
        self.bind('<Return>', lambda e: self.confirm())

    def confirm(self):
        self.quit_callback()  # вызывает root.quit()
        self.destroy()

    def cancel(self):
        self.destroy()