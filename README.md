# Student Database SQLite Activity

A small Flask + SQLite project for the 20 SQL exercises in the supplied activity sheet.

## Requirements
- Python 3.10 or newer
- Visual Studio Code (recommended)

## Run on Windows
Open this folder in VS Code, then choose **Terminal → New Terminal** and run:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

If PowerShell blocks activation, use Command Prompt in VS Code and run:
```cmd
.venv\Scripts\activate.bat
```

## Included
- `app.py` — Flask app, sample data, database initialization, and 20 SQL exercises
- `students.db` — created automatically when the app starts
- `templates/index.html` — interface and sample data table
- `static/style.css` — page styling

## Sample-data notes
The student names are based on the names requested in the conversation. Repeated names are separate student records, each with its own row ID. The courses table intentionally does not contain a BS ME record, so the LEFT JOIN and missing-course queries return a useful example.

The displayed query results are generated from the actual SQLite database. They may differ from earlier illustrative worksheet examples because they are calculated from the exact sample records included here.
