# MIND MAZE – Django Web Application

A starter application for an individual, browser-based puzzle event.

## Included
- Student registration and login
- Individual dashboard and points
- Admin-managed levels and puzzles
- Case-insensitive answer checking
- Level unlocking after all active puzzles in the previous level are solved
- Submission history and leaderboard
- SQLite database for local development

## 1. Requirements
- Python 3.10 or later (Python 3.13 is suitable)
- Internet connection only if you want the optional Google Fonts styling

## 2. Create and activate a virtual environment

Windows PowerShell:
```powershell
cd path\to\mind_maze
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use:
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver
```

## 3. Install packages and prepare the database
```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

## 4. Start the application
```powershell
python manage.py runserver
```
Open:
- Student website: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/

## 5. Add the event content
1. Sign in to `/admin/` with the superuser account.
2. Add Levels in the required order (1, 2, 3, ...).
3. Add one or more active puzzles to each level.
4. For each puzzle, enter the question, accepted answer, optional hint, points, display order and active status.
5. Students register from the home page and solve the puzzles from their dashboard.

Answers are checked after trimming outer spaces and ignoring uppercase/lowercase differences. For example, `CHENNAI` and `chennai` are treated as the same answer. The answer itself is never shown to students.

## Important event setup notes
- Add all levels and questions before students begin.
- Keep at least one active puzzle in every level.
- The next level unlocks only after every active puzzle in the previous active level has been solved.
- The current starter version allows unlimited wrong attempts and awards points once per correctly solved puzzle.
- The leaderboard orders by score. For a production event, add a verified tie-break rule and test it with sample accounts.
- Admin users can see participant submissions in the admin panel.
- This is a local-development starter. Before public hosting, set `DEBUG = False`, use a strong environment-based `SECRET_KEY`, configure `ALLOWED_HOSTS`, HTTPS, secure cookies, database backups and hosting static files. Do not use the sample secret key in production.

## Suggested sample levels
- Level 1 – Number Trail
- Level 2 – Logic Lock
- Level 3 – Word Detective
- Level 4 – Final Mission

Create your own questions and accepted answers in Django Admin.
