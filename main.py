"""Entry point for Smart To-Do List Manager."""

from __future__ import annotations

import os
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from task_manager import TaskManager
from ui import SmartTodoUI

BASE_DIR = Path(__file__).resolve().parent
TASKS_FILE = BASE_DIR / "tasks.json"


def main() -> None:
    """Run the desktop to-do app."""
    os.chdir(BASE_DIR)
    root = tk.Tk()
    root.withdraw()
    try:
        manager = TaskManager(str(TASKS_FILE))
        root.deiconify()
        SmartTodoUI(root, manager)
        root.mainloop()
    except Exception as exc:
        messagebox.showerror("Application Error", f"An unexpected error occurred:\n{exc}")
        root.destroy()


if __name__ == "__main__":
    main()
