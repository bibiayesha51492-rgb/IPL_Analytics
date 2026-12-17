"""Database setup and safe imports for IPL Analytics System."""
from pathlib import Path
import sqlite3
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "ipl.db"
EXCEL_DIR = BASE_DIR / "excel_data"
MASTER_FILE = EXCEL_DIR / "IPL_Analytics_Master_Workbook.xlsx"
TEAM_FILE = EXCEL_DIR / "IPL_Team_Management_2008_2018.xlsx"
MATCH_FILE = EXCEL_DIR / "IPL_Match_Management_2008_2018.xlsx"
PLAYER_FILE = EXCEL_DIR / "IPL_Player_Management_Completed.xlsx"

def connect_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def create_database():
    with connect_db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, password TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS teams(id INTEGER PRIMARY KEY AUTOINCREMENT, team_name TEXT NOT NULL UNIQUE COLLATE NOCASE, captain TEXT, coach TEXT, home_ground TEXT, logo_path TEXT);
        CREATE TABLE IF NOT EXISTS team_seasons(id INTEGER PRIMARY KEY AUTOINCREMENT, season INTEGER NOT NULL, team_name TEXT NOT NULL, captain TEXT, coach TEXT, home_ground TEXT, notes TEXT, UNIQUE(season,team_name));
        CREATE TABLE IF NOT EXISTS matches(id INTEGER PRIMARY KEY AUTOINCREMENT, team1 TEXT NOT NULL, team2 TEXT NOT NULL, venue TEXT NOT NULL DEFAULT '', match_date TEXT NOT NULL, winner TEXT, season TEXT, city TEXT, player_of_match TEXT, result TEXT);
        CREATE TABLE IF NOT EXISTS players(id INTEGER PRIMARY KEY AUTOINCREMENT, player_name TEXT NOT NULL UNIQUE COLLATE NOCASE, team_name TEXT DEFAULT 'Not verified', role TEXT DEFAULT 'Not verified', batting_style TEXT DEFAULT 'Not verified', bowling_style TEXT DEFAULT 'Not verified', notes TEXT);
        CREATE INDEX IF NOT EXISTS idx_matches_date ON matches(match_date);
        CREATE INDEX IF NOT EXISTS idx_matches_winner ON matches(winner);
        CREATE INDEX IF NOT EXISTS idx_matches_team1 ON matches(team1);
        CREATE INDEX IF NOT EXISTS idx_matches_team2 ON matches(team2);
        """)
        # Migrate older databases without discarding user records.
        for table, additions in {
            'teams': [('logo_path','TEXT')],
            'matches': [('winner','TEXT'),('season','TEXT'),('city','TEXT'),('player_of_match','TEXT'),('result','TEXT')],
            'players': [('batting_style',"TEXT DEFAULT 'Not verified'"),('bowling_style',"TEXT DEFAULT 'Not verified'"),('notes','TEXT')],
        }.items():
            cols={r[1] for r in c.execute(f'PRAGMA table_info({table})')}
            for name, typ in additions:
                if name not in cols: c.execute(f'ALTER TABLE {table} ADD COLUMN {name} {typ}')
        # No shared default account is created. The first user creates a private administrator account in login.py.
        # Merge exact duplicate teams safely; keep first row and fill blanks from later rows.
        rows=c.execute('SELECT id,team_name,captain,coach,home_ground,logo_path FROM teams ORDER BY id').fetchall()
        seen={}
        for r in rows:
            key=(r['team_name'] or '').strip().casefold()
            if not key: continue
            if key not in seen: seen[key]=r['id']; continue
            keep=seen[key]
            old=c.execute('SELECT captain,coach,home_ground,logo_path FROM teams WHERE id=?',(keep,)).fetchone()
            vals=[old[i] or r[i+2] for i in range(4)]
            c.execute('UPDATE teams SET captain=?,coach=?,home_ground=?,logo_path=? WHERE id=?',(*vals,keep))
            c.execute('DELETE FROM teams WHERE id=?',(r['id'],))
        c.execute("UPDATE teams SET team_name='Chennai Super Kings' WHERE LOWER(TRIM(team_name))='chennai super kings'")
        c.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_teams_name_nocase ON teams(team_name COLLATE NOCASE)')
        c.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_players_name_nocase ON players(player_name COLLATE NOCASE)')

def import_team_data():
    if not TEAM_FILE.exists(): return 0
    wb=load_workbook(TEAM_FILE,read_only=True,data_only=True); ws=wb['Team_Management']; count=0
    with connect_db() as c:
        for row in ws.iter_rows(min_row=2,values_only=True):
            if not row or not row[0] or not row[1]: continue
            season,name,cap,coach,ground,*rest=row
            c.execute('INSERT OR IGNORE INTO team_seasons(season,team_name,captain,coach,home_ground,notes) VALUES(?,?,?,?,?,?)',(int(season),str(name).strip(),cap,coach,ground,rest[0] if rest else None))
            c.execute("""INSERT INTO teams(team_name,captain,coach,home_ground) VALUES(?,?,?,?)
                ON CONFLICT(team_name) DO UPDATE SET captain=COALESCE(NULLIF(excluded.captain,''),teams.captain),coach=COALESCE(NULLIF(excluded.coach,''),teams.coach),home_ground=COALESCE(NULLIF(excluded.home_ground,''),teams.home_ground)""",(str(name).strip(),cap,coach,ground))
            count+=1
    wb.close(); return count

def import_master_matches():
    if not MASTER_FILE.exists(): return 0
    wb=load_workbook(MASTER_FILE,read_only=True,data_only=True); ws=wb['Matches']; headers=[x for x in next(ws.iter_rows(values_only=True))]; ix={v:i for i,v in enumerate(headers)}; count=0
    with connect_db() as c:
        for row in ws.iter_rows(min_row=2,values_only=True):
            raw_date=row[ix['date']]
            if not raw_date: continue
            date=raw_date.date().isoformat() if hasattr(raw_date,'date') else str(raw_date)[:10]
            if not date[:4].isdigit() or not 2008 <= int(date[:4]) <= 2018: continue
            a,b=row[ix['team_1']],row[ix['team_2']]
            if not a or not b: continue
            vals=(str(a),str(b),str(row[ix['venue']] or ''),date,str(row[ix['winning_team']]) if row[ix['winning_team']] else None,str(row[ix['season']]) if row[ix['season']] else date[:4],str(row[ix['city']] or ''),str(row[ix['player_of_match']]) if row[ix['player_of_match']] else None,str(row[ix['result']]) if row[ix['result']] else None)
            old=c.execute('SELECT id FROM matches WHERE team1=? AND team2=? AND match_date=? ORDER BY id LIMIT 1',(vals[0],vals[1],date)).fetchone()
            if old:
                c.execute('UPDATE matches SET venue=?,winner=?,season=?,city=?,player_of_match=?,result=? WHERE id=?',(vals[2],vals[4],vals[5],vals[6],vals[7],vals[8],old['id']))
            else:
                c.execute('INSERT INTO matches(team1,team2,venue,match_date,winner,season,city,player_of_match,result) VALUES(?,?,?,?,?,?,?,?,?)',vals)
                count+=1
    wb.close(); return count

def import_player_names():
    """Import award-recipient names and source-supplied candidate teams/verified fields."""
    if not PLAYER_FILE.exists(): return 0
    wb=load_workbook(PLAYER_FILE,read_only=True,data_only=True); ws=wb['Player_Management']; count=0
    with connect_db() as c:
        for row in ws.iter_rows(min_row=2,values_only=True):
            if not row or not row[0]: continue
            name=str(row[0]).strip()
            candidate=str(row[1]).strip() if len(row)>1 and row[1] else 'Not verified'
            if candidate != 'Not verified': candidate='Candidate teams (not verified): '+candidate
            role=str(row[2]).strip() if len(row)>2 and row[2] else 'Not verified'
            batting=str(row[3]).strip() if len(row)>3 and row[3] else 'Not verified'
            notes='Name is from the Player of the Match list. Listed teams are candidate teams from match records, not verified player-team assignments; role/style are only supplied where available.'
            c.execute("""INSERT INTO players(player_name,team_name,role,batting_style,bowling_style,notes)
                VALUES(?,?,?,?,?,?)
                ON CONFLICT(player_name) DO UPDATE SET
                team_name=CASE WHEN players.team_name IS NULL OR players.team_name='Not verified' THEN excluded.team_name ELSE players.team_name END,
                role=CASE WHEN players.role IS NULL OR players.role='Not verified' THEN excluded.role ELSE players.role END,
                batting_style=CASE WHEN players.batting_style IS NULL OR players.batting_style='Not verified' THEN excluded.batting_style ELSE players.batting_style END,
                notes=COALESCE(players.notes,excluded.notes)""",(name,candidate,role,batting,'Not verified',notes))
            count += c.execute('SELECT changes()').fetchone()[0]
    wb.close(); return count

def import_excel_data():
    create_database(); teams=import_team_data(); matches=import_master_matches(); players=import_player_names()
    print(f'Database ready. Team-season rows processed: {teams}; new match rows: {matches}; new player names: {players}.')

if __name__=='__main__': import_excel_data()
