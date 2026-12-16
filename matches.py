import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from datetime import date
import csv
from database import connect_db,create_database

def refresh():
    for x in table.get_children():table.delete(x)
    term=search.get().strip()
    with connect_db() as c: rows=c.execute("SELECT id,match_date,season,team1,team2,winner,venue,player_of_match FROM matches WHERE team1 LIKE ? OR team2 LIKE ? OR venue LIKE ? OR match_date LIKE ? ORDER BY match_date DESC,id DESC",(f'%{term}%',)*4).fetchall()
    for r in rows:table.insert('','end',values=tuple(r))
def save():
    a,b=t1.get().strip(),t2.get().strip();d=dt.get().strip();v=venue.get().strip()
    if not a or not b or not d:messagebox.showwarning('Required','Enter both teams and match date.');return
    if a.casefold()==b.casefold():messagebox.showwarning('Invalid teams','A team cannot play itself.');return
    try:
        date.fromisoformat(d)
        with connect_db() as c:c.execute('INSERT INTO matches(team1,team2,venue,match_date,winner,player_of_match) VALUES(?,?,?,?,?,?)',(a,b,v,d,winner.get().strip() or None,pom.get().strip() or None))
        for e in (t1,t2,dt,venue,pom):e.delete(0,'end')
        winner.set('');refresh();messagebox.showinfo('Saved','Match saved successfully.')
    except ValueError:messagebox.showerror('Date format','Enter date as YYYY-MM-DD.')
    except Exception as e:messagebox.showerror('Save failed',str(e))
def export():
    p=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV files','*.csv')],initialfile='IPL_Matches.csv')
    if not p:return
    with connect_db() as c:rows=c.execute('SELECT id,match_date,season,team1,team2,winner,venue,player_of_match FROM matches ORDER BY match_date').fetchall()
    with open(p,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['ID','Date','Season','Team 1','Team 2','Winner','Venue','Player of Match']);w.writerows([tuple(r) for r in rows])
    messagebox.showinfo('Export complete','Match data exported.')
create_database();root=tk.Tk();root.title('Matches Management');root.geometry('1150x700');root.configure(bg='#f3f6fa')
tk.Label(root,text='IPL MATCH MANAGEMENT',font=('Arial',20,'bold'),bg='#f3f6fa',fg='#174f7c').pack(pady=10)
f=tk.Frame(root,bg='white',padx=10,pady=10);f.pack(fill='x',padx=15)
fields=[('Team 1','t1'),('Team 2','t2'),('Match Date (YYYY-MM-DD)','dt'),('Venue (optional)','venue'),('Player of Match (optional)','pom')]
for i,(label,n) in enumerate(fields):tk.Label(f,text=label,bg='white').grid(row=0,column=i,sticky='w',padx=4);e=tk.Entry(f,width=20);e.grid(row=1,column=i,padx=4,pady=5);globals()[n]=e
winner=tk.StringVar();tk.Label(f,text='Winner (optional)',bg='white').grid(row=0,column=5,sticky='w');ttk.Entry(f,textvariable=winner,width=20).grid(row=1,column=5,padx=4)
tk.Button(f,text='Save Match',command=save,bg='#1769aa',fg='white').grid(row=1,column=6,padx=8)
bar=tk.Frame(root,bg='#f3f6fa');bar.pack(fill='x',padx=16,pady=8);tk.Label(bar,text='Search:',bg='#f3f6fa').pack(side='left');search=tk.StringVar();se=tk.Entry(bar,textvariable=search,width=35);se.pack(side='left',padx=5);se.bind('<KeyRelease>',lambda e:refresh());tk.Button(bar,text='Export CSV',command=export).pack(side='right')
cols=('ID','Date','Season','Team 1','Team 2','Winner','Venue','Player of Match');table=ttk.Treeview(root,columns=cols,show='headings')
for col,w in zip(cols,(45,95,75,175,175,175,180,150)):table.heading(col,text=col);table.column(col,width=w,anchor='w')
table.pack(fill='both',expand=True,padx=15,pady=5);tk.Label(root,text='Blank venue/winner values mean the supplied source did not provide that information.',bg='#f3f6fa',fg='#555').pack(pady=5)
refresh();root.mainloop()
