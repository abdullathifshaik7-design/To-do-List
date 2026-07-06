# Smart To-Do List Manager

Smart To-Do List Manager is a modern desktop to-do application built with Python and Tkinter.  
It helps you manage tasks with priorities, due dates, filtering, searching, dashboard analytics, and theme switching.

## Features

- Add, edit, and delete tasks
- Mark tasks as **Pending** or **Completed**
- Clear all completed tasks with one click
- Task fields:
  - Title
  - Description
  - Due Date (`YYYY-MM-DD`)
  - Priority (`High`, `Medium`, `Low`)
  - Status (`Pending`, `Completed`)
- Search tasks by title or description
- Filter by priority and status
- Sort by due date or priority
- Separate sections for pending and completed tasks
- Overdue task highlighting
- Dashboard cards:
  - Total tasks
  - Completed tasks
  - Pending tasks
  - Completion percentage
- Double-click any task row to edit
- Confirmation before deleting tasks
- Light/Dark mode toggle
- Automatic JSON storage in `tasks.json`

## Project Structure

```text
smart-to-do-list/
│
├── main.py              # Application entry point
├── task.py              # Task model class
├── task_manager.py      # Business logic and JSON storage
├── ui.py                # Tkinter user interface
├── tasks.json           # Saved tasks (auto-created)
├── run.bat              # Windows quick launcher
├── requirements.txt
├── README.md
├── .gitignore
└── screenshots/         # Add app screenshots here
```

## Installation

1. Clone or download this project.
2. Open terminal in the project folder.
3. Make sure Python 3.10+ is installed with Tkinter support.
4. (Optional but recommended) create virtual environment:

```bash
python -m venv venv
```

4. Activate virtual environment:

- Windows (PowerShell):

```bash
venv\Scripts\Activate.ps1
```

- Windows (CMD):

```bash
venv\Scripts\activate.bat
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

## How to Run

**Option 1 — Python command**

```bash
python main.py
```

**Option 2 — Windows launcher**

Double-click `run.bat` or run:

```bash
run.bat
```

## Usage Notes

- Keep due date in `YYYY-MM-DD` format.
- Empty title is not allowed.
- Tasks are auto-saved after every create/update/delete/status change.
- If `tasks.json` is missing or invalid, the app safely starts with an empty task list.

## Screenshots

> Add your screenshots here.

- `screenshots/light-mode.png`
- `screenshots/dark-mode.png`
- `screenshots/dashboard.png`

## Ideal For

- Python beginner projects
- GitHub portfolio showcase
- Internship/hackathon submissions
