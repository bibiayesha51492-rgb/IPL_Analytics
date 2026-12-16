from pathlib import Path
from database import connect_db, create_database
BASE_DIR=Path(__file__).resolve().parent
IMAGES_DIR=BASE_DIR/'images'
REPORTS_DIR=BASE_DIR/'reports'
def ensure_ready(): create_database()
def team_names():
    ensure_ready()
    with connect_db() as c: return [r[0] for r in c.execute('SELECT team_name FROM teams ORDER BY team_name')]
