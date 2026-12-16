# IPL Cricket Analytics System

A desktop IPL data-management and analytics application built with Python, Tkinter, SQLite, and Excel.

## Features
- Login screen and dashboard
- Team, player, and match management (add, edit, delete, search)
- IPL statistics and analysis (team wins, team appearances, season totals, Player of the Match awards, venue counts)
- Charts, CSV exports, and full Excel/PDF report generation
- Historical team and match data for 2008–2018

## Requirements
- Python 3.10 or newer
- `openpyxl`
- `reportlab` (PDF report export)
- `Pillow` (team logo image display)
- Tkinter (included with most standard Windows Python installations)

## Setup on Windows
1. Extract the ZIP file.
2. Open the extracted `IPL_Anaytics_system` folder in VS Code.
3. Open Terminal in that folder.
4. Install the dependency:
   ```powershell
   py -m pip install -r requirements.txt
   ```
5. Initialize/import the supplied Excel data:
   ```powershell
   py database.py
   ```
6. Start the application:
   ```powershell
   py main.py
   ```

## First-time login and password safety
- On the first launch, the application asks you to create your own administrator username and password.
- Use a password of at least 8 characters. There is no shared default username or password.
- Existing local databases with existing user accounts remain usable; this first-time setup appears only when the database has no users.
- Do not publish your personal database or share your password.


## Data notes
- Match and team records are scoped to 2008–2018 for this project version.
- The supplied master workbook provides venues, winners, and Player of the Match values for the 696 matches in that period.
- The supplied player workbook is a list of Player of the Match recipients, **not a complete IPL squad roster**. Team lists are labelled candidate teams because the source does not identify which team the award winner represented. Role and batting-style fields are included only where the supplied player workbook provides them; otherwise they are marked `Not verified`.
- The supplied project database was retained and upgraded. A pre-upgrade safety copy is included as `database/ipl_before_upgrade_backup.db`.
- One pre-existing manually entered match record dated 2026 is preserved separately from the 2008–2018 source period; it is retained rather than silently deleted.

## Project structure
- `main.py` – application launcher
- `login.py`, `dashboard.py` – login and navigation
- `teams.py`, `players.py`, `matches.py` – data management screens
- `stats.py`, `analysis.py`, `charts.py`, `report_export.py` – analytics, charts, Excel and PDF reports
- `database.py` – schema setup and Excel imports
- `database/ipl.db` – SQLite database
- `excel_data/` – source workbooks
- `images/` – supplied team logo image files
- `reports/` – exported reports

## GitHub publishing notes
- The `.gitignore` excludes local SQLite database files, Python cache files, virtual environments, and `.env` files.
- Do not commit your local `database/*.db` files or the pre-upgrade backup. The application creates its database locally when started; run `py database.py` to import the supplied Excel data.
