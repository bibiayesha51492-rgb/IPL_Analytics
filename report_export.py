"""Create an Excel workbook and PDF summary from the current SQLite data."""
import tkinter as tk
from tkinter import filedialog,messagebox
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from database import connect_db,create_database

BASE=Path(__file__).resolve().parent

def collect():
    with connect_db() as c:
        return {
            'Teams':[tuple(r) for r in c.execute('SELECT team_name,captain,coach,home_ground,logo_path FROM teams ORDER BY team_name')],
            'Players':[tuple(r) for r in c.execute('SELECT player_name,team_name,role,batting_style,bowling_style,notes FROM players ORDER BY player_name')],
            'Matches':[tuple(r) for r in c.execute('SELECT match_date,season,team1,team2,winner,venue,city,player_of_match,result FROM matches ORDER BY match_date')],
            'Team Wins':[tuple(r) for r in c.execute("SELECT winner,COUNT(*) FROM matches WHERE winner IS NOT NULL AND TRIM(winner)<>'' GROUP BY winner ORDER BY COUNT(*) DESC")],
            'Season Matches':[tuple(r) for r in c.execute("SELECT COALESCE(season,SUBSTR(match_date,1,4)),COUNT(*) FROM matches GROUP BY 1 ORDER BY 1")]
        }
def excel_export():
    path=filedialog.asksaveasfilename(defaultextension='.xlsx',filetypes=[('Excel workbook','*.xlsx')],initialfile='IPL_Analytics_Report.xlsx')
    if not path:return
    data=collect();wb=Workbook();ws=wb.active;ws.title='Summary'
    ws.append(['IPL Analytics System Report']);ws.append(['Generated',datetime.now().strftime('%Y-%m-%d %H:%M')]);ws.append(['Teams',len(data['Teams'])]);ws.append(['Players',len(data['Players'])]);ws.append(['Matches',len(data['Matches'])])
    headers={'Teams':['Team','Captain','Coach','Home Ground','Logo File'],'Players':['Player','Team','Role','Batting Style','Bowling Style','Notes'],'Matches':['Date','Season','Team 1','Team 2','Winner','Venue','City','Player of Match','Result'],'Team Wins':['Team','Wins'],'Season Matches':['Season','Matches']}
    for name,rows in data.items():
        sh=wb.create_sheet(name);sh.append(headers[name])
        for row in rows:sh.append(list(row))
        sh.freeze_panes='A2';sh.auto_filter.ref=sh.dimensions
        for col in sh.columns:
            letter=col[0].column_letter;sh.column_dimensions[letter].width=min(42,max(14,max(len(str(cell.value or '')) for cell in col)+2))
    wb.save(path);messagebox.showinfo('Export complete',f'Excel report saved:\n{path}')
def pdf_export():
    path=filedialog.asksaveasfilename(defaultextension='.pdf',filetypes=[('PDF file','*.pdf')],initialfile='IPL_Analytics_Report.pdf')
    if not path:return
    data=collect();styles=getSampleStyleSheet();doc=SimpleDocTemplate(path,pagesize=landscape(A4),rightMargin=28,leftMargin=28,topMargin=28,bottomMargin=28);story=[]
    story.append(Paragraph('IPL Cricket Analytics System',styles['Title']));story.append(Paragraph('Data summary and key analysis',styles['Heading2']));story.append(Paragraph(f"Generated: {datetime.now():%Y-%m-%d %H:%M} | Teams: {len(data['Teams'])} | Player names: {len(data['Players'])} | Match records: {len(data['Matches'])}",styles['BodyText']));story.append(Spacer(1,14))
    for name in ['Team Wins','Season Matches']:
        story.append(Paragraph(name,styles['Heading2']));table=Table([[('Team' if name=='Team Wins' else 'Season'),('Wins' if name=='Team Wins' else 'Matches')]]+[[str(x or '') for x in r] for r in data[name][:30]],repeatRows=1)
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#174f7c')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.35,colors.grey),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#edf3f8')]),('PADDING',(0,0),(-1,-1),5)]));story.append(table);story.append(Spacer(1,12))
    story.append(Paragraph('Data quality note',styles['Heading2']));story.append(Paragraph('The supplied player list contains Player of the Match recipients and is not a complete IPL squad roster. Player team, role, and playing-style fields marked “Not verified” should not be treated as confirmed facts. Blank match fields mean the source did not provide that value.',styles['BodyText']))
    doc.build(story);messagebox.showinfo('Export complete',f'PDF report saved:\n{path}')
create_database();root=tk.Tk();root.title('IPL Reports Export');root.geometry('520x330');root.configure(bg='#f3f6fa')
tk.Label(root,text='EXPORT IPL REPORTS',font=('Arial',20,'bold'),fg='#174f7c',bg='#f3f6fa').pack(pady=30)
tk.Label(root,text='Create a report using the current database records.',bg='#f3f6fa').pack(pady=5)
tk.Button(root,text='Export Full Excel Workbook',width=30,command=excel_export,bg='#1769aa',fg='white').pack(pady=12)
tk.Button(root,text='Export PDF Summary',width=30,command=pdf_export,bg='#1769aa',fg='white').pack(pady=8)
root.mainloop()
