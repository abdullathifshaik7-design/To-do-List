"""Task manager business logic for Smart To-Do List Manager."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from task import DATE_FORMAT, Task


class TaskManager:
    """Manage task collection and persistence."""

    def __init__(self, storage_file: str = "tasks.json") -> None:
        self.storage_path = Path(storage_file)
        self.tasks: list[Task] = []
        self.load_tasks()

    def add_task(self, task: Task) -> tuple[bool, str]:
        """Add a validated task and persist."""
        is_valid, message = task.validate()
        if not is_valid:
            return False, message
        self.tasks.append(task)
        self.save_tasks()
        return True, "Task added successfully."

    def delete_task(self, index: int) -> tuple[bool, str]:
        """Delete task by list index."""
        if not 0 <= index < len(self.tasks):
            return False, "Invalid task selection."
        self.tasks.pop(index)
        self.save_tasks()
        return True, "Task deleted successfully."

    def edit_task(self, index: int, updated_task: Task) -> tuple[bool, str]:
        """Update an existing task."""
        if not 0 <= index < len(self.tasks):
            return False, "Invalid task selection."
        is_valid, message = updated_task.validate()
        if not is_valid:
            return False, message
        self.tasks[index] = updated_task
        self.save_tasks()
        return True, "Task updated successfully."

    def complete_task(self, index: int, completed: bool = True) -> tuple[bool, str]:
        """Mark a task completed or pending."""
        if not 0 <= index < len(self.tasks):
            return False, "Invalid task selection."
        self.tasks[index].status = "Completed" if completed else "Pending"
        self.save_tasks()
        return True, "Task status updated successfully."

    def pending_task(self, index: int) -> tuple[bool, str]:
        """Mark a task as pending."""
        return self.complete_task(index, completed=False)

    def clear_completed_tasks(self) -> int:
        """Remove all completed tasks and return removed count."""
        before = len(self.tasks)
        self.tasks = [task for task in self.tasks if task.status != "Completed"]
        removed_count = before - len(self.tasks)
        if removed_count > 0:
            self.save_tasks()
        return removed_count

    def save_tasks(self) -> None:
        """Persist tasks to JSON file."""
        try:
            data = [task.to_dict() for task in self.tasks]
            self.storage_path.write_text(json.dumps(data, indent=4), encoding="utf-8")
        except OSError as exc:
            raise OSError(f"Unable to save tasks to {self.storage_path}: {exc}") from exc

    def load_tasks(self) -> None:
        """Load tasks from JSON file."""
        if not self.storage_path.exists():
            self.tasks = []
            return
        try:
            content = self.storage_path.read_text(encoding="utf-8").strip()
            if not content:
                self.tasks = []
                return
            payload = json.loads(content)
            if not isinstance(payload, list):
                self.tasks = []
                return
            self.tasks = [Task.from_dict(item) for item in payload if isinstance(item, dict)]
        except (OSError, json.JSONDecodeError):
            self.tasks = []

    def search_tasks(self, query: str) -> list[tuple[int, Task]]:
        """Search tasks by title or description."""
        normalized = query.strip().lower()
        if not normalized:
            return list(enumerate(self.tasks))
        results: list[tuple[int, Task]] = []
        for index, task in enumerate(self.tasks):
            if normalized in task.title.lower() or normalized in task.description.lower():
                results.append((index, task))
        return results

    def filter_tasks(
        self,
        tasks_with_index: list[tuple[int, Task]],
        priority: str = "All",
        status: str = "All",
    ) -> list[tuple[int, Task]]:
        """Filter tasks by priority and status."""
        filtered = tasks_with_index
        if priority != "All":
            filtered = [(idx, task) for idx, task in filtered if task.priority == priority]
        if status != "All":
            filtered = [(idx, task) for idx, task in filtered if task.status == status]
        return filtered

    def sort_tasks(self, tasks_with_index: list[tuple[int, Task]], sort_by: str) -> list[tuple[int, Task]]:
        """Sort tasks by due date or priority."""
        if sort_by == "Due Date":
            return sorted(tasks_with_index, key=lambda item: self._due_date_sort_key(item[1]))
        if sort_by == "Priority":
            priority_weight = {"High": 0, "Medium": 1, "Low": 2}
            return sorted(tasks_with_index, key=lambda item: priority_weight.get(item[1].priority, 99))
        return tasks_with_index

    @staticmethod
    def _due_date_sort_key(task: Task) -> tuple[int, datetime]:
        """Sort empty/invalid due dates to the end."""
        if not task.due_date:
            return 1, datetime.max
        try:
            return 0, datetime.strptime(task.due_date, DATE_FORMAT)
        except ValueError:
            return 1, datetime.max

    def get_dashboard_stats(self) -> dict:
        """Return total, completed, pending, and completion percentage."""
        total = len(self.tasks)
        completed = sum(task.status == "Completed" for task in self.tasks)
        pending = total - completed
        percent = (completed / total * 100) if total else 0
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "percentage": round(percent, 1),
        }
