"""Task model for Smart To-Do List Manager."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime


DATE_FORMAT = "%Y-%m-%d"


@dataclass
class Task:
    """Represents a single to-do task."""

    title: str
    description: str = ""
    due_date: str = ""
    priority: str = "Medium"
    status: str = "Pending"

    def to_dict(self) -> dict:
        """Convert task object to dictionary for JSON storage."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create task object from dictionary loaded from JSON."""
        return cls(
            title=data.get("title", "").strip(),
            description=data.get("description", "").strip(),
            due_date=data.get("due_date", "").strip(),
            priority=data.get("priority", "Medium"),
            status=data.get("status", "Pending"),
        )

    def is_overdue(self) -> bool:
        """Return True if due date is before today and task is pending."""
        if self.status == "Completed" or not self.due_date:
            return False
        try:
            due = datetime.strptime(self.due_date, DATE_FORMAT).date()
            return due < datetime.now().date()
        except ValueError:
            return False

    def validate(self) -> tuple[bool, str]:
        """Validate task details."""
        if not self.title.strip():
            return False, "Task title cannot be empty."
        if self.priority not in {"High", "Medium", "Low"}:
            return False, "Priority must be High, Medium, or Low."
        if self.status not in {"Pending", "Completed"}:
            return False, "Status must be Pending or Completed."
        if self.due_date:
            try:
                datetime.strptime(self.due_date, DATE_FORMAT)
            except ValueError:
                return False, "Due date must be in YYYY-MM-DD format."
        return True, ""
