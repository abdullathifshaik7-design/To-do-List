"""Tkinter UI for Smart To-Do List Manager."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from task import DATE_FORMAT, Task
from task_manager import TaskManager


class SmartTodoUI:
    """Main user interface class for the to-do app."""

    def __init__(self, root: tk.Tk, task_manager: TaskManager) -> None:
        self.root = root
        self.task_manager = task_manager

        self.root.title("Smart To-Do List Manager")
        self.root.geometry("1100x720")
        self.root.minsize(980, 620)

        self.is_dark_mode = False
        self.theme = {}

        self.search_var = tk.StringVar()
        self.priority_filter_var = tk.StringVar(value="All")
        self.status_filter_var = tk.StringVar(value="All")
        self.sort_var = tk.StringVar(value="Default")

        self.title_var = tk.StringVar()
        self.due_date_var = tk.StringVar()
        self.priority_var = tk.StringVar(value="Medium")
        self.status_var = tk.StringVar(value="Pending")

        self.description_text: tk.Text | None = None
        self._search_trace: str | None = None

        self.pending_mapping: list[int] = []
        self.completed_mapping: list[int] = []
        self.editing_index: int | None = None

        self.total_label: ttk.Label | None = None
        self.completed_label: ttk.Label | None = None
        self.pending_label: ttk.Label | None = None
        self.percent_label: ttk.Label | None = None

        self.pending_tree: ttk.Treeview | None = None
        self.completed_tree: ttk.Treeview | None = None

        self.style = ttk.Style()
        self.apply_theme(light=True)
        self.build_ui()
        self.refresh_views()

    def apply_theme(self, light: bool) -> None:
        """Apply light or dark color theme."""
        if light:
            self.theme = {
                "bg": "#F3F6FB",
                "panel": "#FFFFFF",
                "text": "#1F2937",
                "subtext": "#4B5563",
                "accent": "#2563EB",
                "input_bg": "#FFFFFF",
                "input_fg": "#111827",
                "tree_alt": "#F8FAFC",
            }
            theme_name = "clam"
        else:
            self.theme = {
                "bg": "#0F172A",
                "panel": "#1E293B",
                "text": "#E2E8F0",
                "subtext": "#CBD5E1",
                "accent": "#3B82F6",
                "input_bg": "#334155",
                "input_fg": "#F8FAFC",
                "tree_alt": "#273449",
            }
            theme_name = "clam"

        self.style.theme_use(theme_name)
        self.style.configure("App.TFrame", background=self.theme["bg"])
        self.style.configure("Panel.TFrame", background=self.theme["panel"])
        self.style.configure("Title.TLabel", background=self.theme["panel"], foreground=self.theme["text"], font=("Segoe UI", 14, "bold"))
        self.style.configure("SubTitle.TLabel", background=self.theme["panel"], foreground=self.theme["subtext"], font=("Segoe UI", 10))
        self.style.configure("App.TLabel", background=self.theme["panel"], foreground=self.theme["text"], font=("Segoe UI", 10))
        self.style.configure("Dashboard.TLabel", background=self.theme["panel"], foreground=self.theme["accent"], font=("Segoe UI", 16, "bold"))
        self.style.configure("App.TButton", font=("Segoe UI", 10, "bold"), padding=6)
        self.style.map("App.TButton", background=[("active", self.theme["accent"])], foreground=[("active", "#FFFFFF")])
        self.style.configure("App.TEntry", fieldbackground=self.theme["input_bg"], foreground=self.theme["input_fg"])
        self.style.configure("App.TCombobox", fieldbackground=self.theme["input_bg"], foreground=self.theme["input_fg"])
        self.style.configure(
            "Treeview",
            background=self.theme["panel"],
            foreground=self.theme["text"],
            fieldbackground=self.theme["panel"],
            rowheight=28,
            borderwidth=0,
        )
        self.style.configure("Treeview.Heading", background=self.theme["accent"], foreground="#FFFFFF", font=("Segoe UI", 10, "bold"))
        self.style.map("Treeview", background=[("selected", self.theme["accent"])], foreground=[("selected", "#FFFFFF")])

        self.root.configure(bg=self.theme["bg"])

    def build_ui(self) -> None:
        """Create the app layout."""
        self.main = ttk.Frame(self.root, style="App.TFrame", padding=16)
        self.main.pack(fill=tk.BOTH, expand=True)

        self.main.columnconfigure(0, weight=1)
        self.main.columnconfigure(1, weight=2)
        self.main.rowconfigure(2, weight=1)

        self.build_form_panel()
        self.build_dashboard_panel()
        self.build_filter_panel()
        self.build_tasks_panel()

    def build_form_panel(self) -> None:
        """Build left side task form."""
        form_frame = ttk.Frame(self.main, style="Panel.TFrame", padding=14)
        form_frame.grid(row=0, column=0, rowspan=3, sticky="nsew", padx=(0, 10))
        form_frame.columnconfigure(0, weight=1)

        ttk.Label(form_frame, text="Create / Edit Task", style="Title.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))
        ttk.Label(form_frame, text="Title", style="App.TLabel").grid(row=1, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.title_var).grid(row=2, column=0, sticky="ew", pady=(4, 8))

        ttk.Label(form_frame, text="Description", style="App.TLabel").grid(row=3, column=0, sticky="w")
        desc_frame = ttk.Frame(form_frame, style="Panel.TFrame")
        desc_frame.grid(row=4, column=0, sticky="ew", pady=(4, 8))
        desc_frame.columnconfigure(0, weight=1)

        self.description_text = tk.Text(
            desc_frame,
            height=4,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            bg=self.theme["input_bg"],
            fg=self.theme["input_fg"],
            relief=tk.FLAT,
            padx=6,
            pady=6,
        )
        desc_scroll = ttk.Scrollbar(desc_frame, orient=tk.VERTICAL, command=self.description_text.yview)
        self.description_text.configure(yscrollcommand=desc_scroll.set)
        self.description_text.grid(row=0, column=0, sticky="nsew")
        desc_scroll.grid(row=0, column=1, sticky="ns")

        ttk.Label(form_frame, text="Due Date (YYYY-MM-DD)", style="App.TLabel").grid(row=5, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.due_date_var).grid(row=6, column=0, sticky="ew", pady=(4, 8))

        ttk.Label(form_frame, text="Priority", style="App.TLabel").grid(row=7, column=0, sticky="w")
        ttk.Combobox(
            form_frame,
            textvariable=self.priority_var,
            values=["High", "Medium", "Low"],
            state="readonly",
        ).grid(row=8, column=0, sticky="ew", pady=(4, 8))

        ttk.Label(form_frame, text="Status", style="App.TLabel").grid(row=9, column=0, sticky="w")
        ttk.Combobox(
            form_frame,
            textvariable=self.status_var,
            values=["Pending", "Completed"],
            state="readonly",
        ).grid(row=10, column=0, sticky="ew", pady=(4, 12))

        action_frame = ttk.Frame(form_frame, style="Panel.TFrame")
        action_frame.grid(row=11, column=0, sticky="ew")
        action_frame.columnconfigure(0, weight=1)
        action_frame.columnconfigure(1, weight=1)
        action_frame.columnconfigure(2, weight=1)

        ttk.Button(action_frame, text="Add Task", style="App.TButton", command=self.add_task).grid(row=0, column=0, padx=2, sticky="ew")
        ttk.Button(action_frame, text="Update", style="App.TButton", command=self.update_task).grid(row=0, column=1, padx=2, sticky="ew")
        ttk.Button(action_frame, text="Reset", style="App.TButton", command=self.reset_form).grid(row=0, column=2, padx=2, sticky="ew")

        action_frame_2 = ttk.Frame(form_frame, style="Panel.TFrame")
        action_frame_2.grid(row=12, column=0, sticky="ew", pady=(10, 0))
        action_frame_2.columnconfigure(0, weight=1)
        action_frame_2.columnconfigure(1, weight=1)
        action_frame_2.columnconfigure(2, weight=1)

        ttk.Button(action_frame_2, text="Delete", style="App.TButton", command=self.delete_selected_task).grid(row=0, column=0, padx=2, sticky="ew")
        ttk.Button(action_frame_2, text="Mark Completed", style="App.TButton", command=lambda: self.set_selected_task_status(True)).grid(row=0, column=1, padx=2, sticky="ew")
        ttk.Button(action_frame_2, text="Mark Pending", style="App.TButton", command=lambda: self.set_selected_task_status(False)).grid(row=0, column=2, padx=2, sticky="ew")

        action_frame_3 = ttk.Frame(form_frame, style="Panel.TFrame")
        action_frame_3.grid(row=13, column=0, sticky="ew", pady=(10, 0))
        action_frame_3.columnconfigure(0, weight=1)
        action_frame_3.columnconfigure(1, weight=1)

        ttk.Button(action_frame_3, text="Clear Completed", style="App.TButton", command=self.clear_completed).grid(row=0, column=0, padx=2, sticky="ew")
        ttk.Button(action_frame_3, text="Toggle Dark Mode", style="App.TButton", command=self.toggle_dark_mode).grid(row=0, column=1, padx=2, sticky="ew")

    def build_dashboard_panel(self) -> None:
        """Build top dashboard with quick stats."""
        dashboard = ttk.Frame(self.main, style="Panel.TFrame", padding=12)
        dashboard.grid(row=0, column=1, sticky="nsew", pady=(0, 10))

        dashboard.columnconfigure(0, weight=1)
        dashboard.columnconfigure(1, weight=1)
        dashboard.columnconfigure(2, weight=1)
        dashboard.columnconfigure(3, weight=1)

        self.total_label = ttk.Label(dashboard, text="0", style="Dashboard.TLabel")
        self.completed_label = ttk.Label(dashboard, text="0", style="Dashboard.TLabel")
        self.pending_label = ttk.Label(dashboard, text="0", style="Dashboard.TLabel")
        self.percent_label = ttk.Label(dashboard, text="0%", style="Dashboard.TLabel")

        stats = [
            ("Total Tasks", self.total_label),
            ("Completed", self.completed_label),
            ("Pending", self.pending_label),
            ("Completion %", self.percent_label),
        ]
        for col, (title, value_label) in enumerate(stats):
            cell = ttk.Frame(dashboard, style="Panel.TFrame")
            cell.grid(row=0, column=col, sticky="nsew")
            ttk.Label(cell, text=title, style="SubTitle.TLabel").grid(row=0, column=0, sticky="n")
            value_label.grid(row=1, column=0, sticky="n")

    def build_filter_panel(self) -> None:
        """Build search and filter controls."""
        filter_frame = ttk.Frame(self.main, style="Panel.TFrame", padding=12)
        filter_frame.grid(row=1, column=1, sticky="nsew", pady=(0, 10))
        filter_frame.columnconfigure(0, weight=2)
        filter_frame.columnconfigure(1, weight=1)
        filter_frame.columnconfigure(2, weight=1)
        filter_frame.columnconfigure(3, weight=1)

        ttk.Label(filter_frame, text="Search", style="App.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Entry(filter_frame, textvariable=self.search_var).grid(row=1, column=0, sticky="ew", padx=(0, 8))
        if self._search_trace:
            self.search_var.trace_remove("write", self._search_trace)
        self._search_trace = self.search_var.trace_add("write", lambda *_: self.refresh_views())

        ttk.Label(filter_frame, text="Priority Filter", style="App.TLabel").grid(row=0, column=1, sticky="w")
        priority_filter = ttk.Combobox(
            filter_frame,
            textvariable=self.priority_filter_var,
            values=["All", "High", "Medium", "Low"],
            state="readonly",
        )
        priority_filter.grid(row=1, column=1, sticky="ew", padx=(0, 8))
        priority_filter.bind("<<ComboboxSelected>>", lambda _event: self.refresh_views())

        ttk.Label(filter_frame, text="Status Filter", style="App.TLabel").grid(row=0, column=2, sticky="w")
        status_filter = ttk.Combobox(
            filter_frame,
            textvariable=self.status_filter_var,
            values=["All", "Pending", "Completed"],
            state="readonly",
        )
        status_filter.grid(row=1, column=2, sticky="ew", padx=(0, 8))
        status_filter.bind("<<ComboboxSelected>>", lambda _event: self.refresh_views())

        ttk.Label(filter_frame, text="Sort By", style="App.TLabel").grid(row=0, column=3, sticky="w")
        sorter = ttk.Combobox(
            filter_frame,
            textvariable=self.sort_var,
            values=["Default", "Due Date", "Priority"],
            state="readonly",
        )
        sorter.grid(row=1, column=3, sticky="ew")
        sorter.bind("<<ComboboxSelected>>", lambda _event: self.refresh_views())

    def build_tasks_panel(self) -> None:
        """Build pending and completed tasks tables."""
        tasks_frame = ttk.Frame(self.main, style="Panel.TFrame", padding=10)
        tasks_frame.grid(row=2, column=1, sticky="nsew")
        tasks_frame.columnconfigure(0, weight=1)
        tasks_frame.columnconfigure(1, weight=1)
        tasks_frame.rowconfigure(1, weight=1)

        ttk.Label(tasks_frame, text="Pending Tasks", style="Title.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Label(tasks_frame, text="Completed Tasks", style="Title.TLabel").grid(row=0, column=1, sticky="w")

        columns = ("title", "due", "priority", "flags")

        pending_container = ttk.Frame(tasks_frame, style="Panel.TFrame")
        pending_container.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        pending_container.rowconfigure(0, weight=1)
        pending_container.columnconfigure(0, weight=1)

        completed_container = ttk.Frame(tasks_frame, style="Panel.TFrame")
        completed_container.grid(row=1, column=1, sticky="nsew")
        completed_container.rowconfigure(0, weight=1)
        completed_container.columnconfigure(0, weight=1)

        self.pending_tree = ttk.Treeview(pending_container, columns=columns, show="headings", selectmode="browse")
        self.completed_tree = ttk.Treeview(completed_container, columns=columns, show="headings", selectmode="browse")

        for tree in (self.pending_tree, self.completed_tree):
            tree.heading("title", text="Title")
            tree.heading("due", text="Due Date")
            tree.heading("priority", text="Priority")
            tree.heading("flags", text="Flags")
            tree.column("title", width=220, anchor="w")
            tree.column("due", width=95, anchor="center")
            tree.column("priority", width=80, anchor="center")
            tree.column("flags", width=120, anchor="center")
            tree.tag_configure("overdue", foreground="#DC2626")
            tree.tag_configure("normal", foreground=self.theme["text"])

        pending_scroll = ttk.Scrollbar(pending_container, orient=tk.VERTICAL, command=self.pending_tree.yview)
        completed_scroll = ttk.Scrollbar(completed_container, orient=tk.VERTICAL, command=self.completed_tree.yview)
        self.pending_tree.configure(yscrollcommand=pending_scroll.set)
        self.completed_tree.configure(yscrollcommand=completed_scroll.set)

        self.pending_tree.grid(row=0, column=0, sticky="nsew")
        pending_scroll.grid(row=0, column=1, sticky="ns")
        self.completed_tree.grid(row=0, column=0, sticky="nsew")
        completed_scroll.grid(row=0, column=1, sticky="ns")

        self.pending_tree.bind("<Double-1>", lambda _event: self.load_selected_to_form(self.pending_tree, self.pending_mapping))
        self.completed_tree.bind("<Double-1>", lambda _event: self.load_selected_to_form(self.completed_tree, self.completed_mapping))
        self.pending_tree.bind("<<TreeviewSelect>>", lambda _event: self._clear_other_selection(self.completed_tree))
        self.completed_tree.bind("<<TreeviewSelect>>", lambda _event: self._clear_other_selection(self.pending_tree))

    def _clear_other_selection(self, other_tree: ttk.Treeview) -> None:
        """Keep only one active selection across pending/completed tables."""
        if other_tree.selection():
            other_tree.selection_remove(other_tree.selection())

    def _get_description(self) -> str:
        """Read description from multi-line text box."""
        if not self.description_text:
            return ""
        return self.description_text.get("1.0", tk.END).strip()

    def _set_description(self, value: str) -> None:
        """Write description into multi-line text box."""
        if not self.description_text:
            return
        self.description_text.delete("1.0", tk.END)
        self.description_text.insert("1.0", value)

    def _build_task_from_form(self) -> Task:
        """Create task instance from current form values."""
        return Task(
            title=self.title_var.get().strip(),
            description=self._get_description(),
            due_date=self.due_date_var.get().strip(),
            priority=self.priority_var.get(),
            status=self.status_var.get(),
        )

    def add_task(self) -> None:
        """Handle add task action."""
        task = self._build_task_from_form()
        success, message = self.task_manager.add_task(task)
        if success:
            self.reset_form(clear_message=False)
            self.refresh_views()
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Validation Error", message)

    def update_task(self) -> None:
        """Handle edit task action for selected index."""
        if self.editing_index is None:
            messagebox.showwarning("Selection Required", "Double click a task to edit it first.")
            return
        task = self._build_task_from_form()
        success, message = self.task_manager.edit_task(self.editing_index, task)
        if success:
            self.editing_index = None
            self.reset_form(clear_message=False)
            self.refresh_views()
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)

    def delete_selected_task(self) -> None:
        """Delete currently selected task from either task table."""
        index = self._get_selected_global_index()
        if index is None:
            messagebox.showwarning("Selection Required", "Select a task to delete.")
            return
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            return
        success, message = self.task_manager.delete_task(index)
        if success:
            if self.editing_index == index:
                self.editing_index = None
            self.refresh_views()
            self.reset_form(clear_message=True)
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)

    def set_selected_task_status(self, completed: bool) -> None:
        """Mark selected task as completed or pending."""
        index = self._get_selected_global_index()
        if index is None:
            messagebox.showwarning("Selection Required", "Select a task first.")
            return
        success, message = self.task_manager.complete_task(index, completed=completed)
        if success:
            self.refresh_views()
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)

    def clear_completed(self) -> None:
        """Delete all completed tasks."""
        if not messagebox.askyesno("Confirm Clear", "Remove all completed tasks?"):
            return
        removed = self.task_manager.clear_completed_tasks()
        self.refresh_views()
        messagebox.showinfo("Done", f"Cleared {removed} completed task(s).")

    def toggle_dark_mode(self) -> None:
        """Switch between light and dark theme."""
        saved_description = self._get_description()
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme(light=not self.is_dark_mode)
        self.rebuild_ui()
        self._set_description(saved_description)

    def rebuild_ui(self) -> None:
        """Recreate UI to apply theme updates cleanly."""
        for widget in self.root.winfo_children():
            widget.destroy()
        self.build_ui()
        self.refresh_views()

    def reset_form(self, clear_message: bool = True) -> None:
        """Reset task form to defaults."""
        self.title_var.set("")
        self._set_description("")
        self.due_date_var.set("")
        self.priority_var.set("Medium")
        self.status_var.set("Pending")
        self.editing_index = None
        if clear_message:
            return

    def load_selected_to_form(self, tree: ttk.Treeview, mapping: list[int]) -> None:
        """Load selected row into form for editing via double click."""
        selected = tree.selection()
        if not selected:
            return
        row_id = selected[0]
        try:
            visual_index = int(row_id)
        except ValueError:
            return
        if not 0 <= visual_index < len(mapping):
            return
        task_index = mapping[visual_index]
        task = self.task_manager.tasks[task_index]
        self.editing_index = task_index
        self.title_var.set(task.title)
        self._set_description(task.description)
        self.due_date_var.set(task.due_date)
        self.priority_var.set(task.priority)
        self.status_var.set(task.status)

    def _get_selected_global_index(self) -> int | None:
        """Return selected task index from pending or completed table."""
        pending_sel = self.pending_tree.selection() if self.pending_tree else ()
        completed_sel = self.completed_tree.selection() if self.completed_tree else ()

        if pending_sel:
            try:
                visual_index = int(pending_sel[0])
                return self.pending_mapping[visual_index]
            except (ValueError, IndexError):
                return None
        if completed_sel:
            try:
                visual_index = int(completed_sel[0])
                return self.completed_mapping[visual_index]
            except (ValueError, IndexError):
                return None
        return None

    def refresh_views(self) -> None:
        """Refresh dashboard and task tables."""
        self.refresh_dashboard()
        self.refresh_task_tables()

    def refresh_dashboard(self) -> None:
        """Refresh dashboard metrics."""
        stats = self.task_manager.get_dashboard_stats()
        if self.total_label:
            self.total_label.config(text=str(stats["total"]))
        if self.completed_label:
            self.completed_label.config(text=str(stats["completed"]))
        if self.pending_label:
            self.pending_label.config(text=str(stats["pending"]))
        if self.percent_label:
            self.percent_label.config(text=f"{stats['percentage']}%")

    def refresh_task_tables(self) -> None:
        """Apply search/filter/sort and render rows."""
        if not self.pending_tree or not self.completed_tree:
            return

        for tree in (self.pending_tree, self.completed_tree):
            for row in tree.get_children():
                tree.delete(row)

        tasks = self.task_manager.search_tasks(self.search_var.get())
        tasks = self.task_manager.filter_tasks(
            tasks,
            priority=self.priority_filter_var.get(),
            status=self.status_filter_var.get(),
        )
        tasks = self.task_manager.sort_tasks(tasks, self.sort_var.get())

        pending_tasks = [(idx, task) for idx, task in tasks if task.status == "Pending"]
        completed_tasks = [(idx, task) for idx, task in tasks if task.status == "Completed"]

        self.pending_mapping = [idx for idx, _ in pending_tasks]
        self.completed_mapping = [idx for idx, _ in completed_tasks]

        for row_num, (_idx, task) in enumerate(pending_tasks):
            flags = []
            if task.is_overdue():
                flags.append("Overdue")
            if task.due_date and not self._is_valid_date(task.due_date):
                flags.append("Invalid Date")

            tag = "overdue" if task.is_overdue() else "normal"
            self.pending_tree.insert(
                "",
                tk.END,
                iid=str(row_num),
                values=(task.title, task.due_date or "-", task.priority, ", ".join(flags) if flags else "-"),
                tags=(tag,),
            )

        for row_num, (_idx, task) in enumerate(completed_tasks):
            self.completed_tree.insert(
                "",
                tk.END,
                iid=str(row_num),
                values=(task.title, task.due_date or "-", task.priority, "Done"),
                tags=("normal",),
            )

    @staticmethod
    def _is_valid_date(value: str) -> bool:
        try:
            datetime.strptime(value, DATE_FORMAT)
            return True
        except ValueError:
            return False
