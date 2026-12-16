import tkinter as tk
from tkinter import ttk,messagebox,filedialog
import csv
from database import connect_db,create_database

def refresh():
    for x in table.get_children():table.delete(x)
    term=search.get().strip()
    with connect_db() as c:rows=c.execute('SELECT id,player_name,team_name,role,batting_style,bowling_style FROM players WHERE player_name LIKE ? OR team_name LIKE ? ORDER BY player_name',(f'%{term}%',f'%{term}%')).fetchall()
    for r in rows:table.insert('','end',values=tuple(r))
def save():
    name=player.get().strip()
    if not name:messagebox.showwarning('Required','Enter player name.');return
    try:
        with connect_db() as c:
            if selected.get():c.execute('UPDATE players SET player_name=?,team_name=?,role=?,batting_style=?,bowling_style=? WHERE id=?',(name,team.get().strip() or 'Not verified',role.get() or 'Not verified',bat.get() or 'Not verified',bowl.get() or 'Not verified',selected.get()))
            else:c.execute('INSERT INTO players(player_name,team_name,role,batting_style,bowling_style,notes) VALUES(?,?,?,?,? ,?)',(name,team.get().strip() or 'Not verified',role.get() or 'Not verified',bat.get() or 'Not verified',bowl.get() or 'Not verified','Entered/edited in the application.'))
        clear();refresh()
    except Exception as e:messagebox.showerror('Save failed',str(e))
def clear():
    selected.set('')
    for e in (player,team):e.delete(0,'end')
    role.set('');bat.set('');bowl.set('')
def choose(_=None):
    it=table.focus()
    if not it:return
    v=table.item(it,'values');selected.set(v[0]);player.delete(0,'end');player.insert(0,v[1]);team.delete(0,'end');team.insert(0,v[2]);role.set(v[3]);bat.set(v[4]);bowl.set(v[5])
def delete():
    if not selected.get():messagebox.showinfo('Select player','Select a player row first.');return
    if messagebox.askyesno('Confirm','Delete selected player?'):
        with connect_db() as c:c.execute('DELETE FROM players WHERE id=?',(selected.get(),))
        clear();refresh()
def export():
    p=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],initialfile='IPL_Players.csv')
    if not p:return
    with connect_db() as c:rows=c.execute('SELECT player_name,team_name,role,batting_style,bowling_style FROM players ORDER BY player_name').fetchall()
    with open(p,'w',newline='',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(['Player','Team','Role','Batting style','Bowling style']);w.writerows([tuple(r) for r in rows])
    messagebox.showinfo('Export','Player list exported.')
create_database();root=tk.Tk();root.title('Players Management');root.geometry('1050x680');root.configure(bg='#f3f6fa')
tk.Label(root,text='IPL PLAYERS MANAGEMENT',font=('Arial',20,'bold'),bg='#f3f6fa',fg='#174f7c').pack(pady=12)
f=tk.Frame(root,bg='white',padx=10,pady=10);f.pack(fill='x',padx=15)
for i,(lab,n) in enumerate([('Player Name','player'),('Team / Teams','team')]):tk.Label(f,text=lab,bg='white').grid(row=0,column=i,sticky='w');e=tk.Entry(f,width=27);e.grid(row=1,column=i,padx=5);globals()[n]=e
for i,(lab,n,vals) in enumerate([('Role','role',['Batsman','Bowler','All-rounder','Wicketkeeper','Not verified']),('Batting Style','bat',['Right-hand','Left-hand','Not verified']),('Bowling Style','bowl',['Right-arm fast','Left-arm fast','Right-arm spin','Left-arm spin','Not verified'])],2):tk.Label(f,text=lab,bg='white').grid(row=0,column=i,sticky='w');v=tk.StringVar();ttk.Combobox(f,textvariable=v,values=vals,width=20,state='readonly').grid(row=1,column=i,padx=5);globals()[n]=v
selected=tk.StringVar();actions=tk.Frame(root,bg='#f3f6fa');actions.pack(pady=8)
for label,fn in [('Save / Update',save),('Clear',clear),('Delete Selected',delete),('Export CSV',export)]:tk.Button(actions,text=label,command=fn,bg='#1769aa',fg='white',padx=9).pack(side='left',padx=4)
bar=tk.Frame(root,bg='#f3f6fa');bar.pack(fill='x',padx=16);tk.Label(bar,text='Search:',bg='#f3f6fa').pack(side='left');search=tk.StringVar();s=tk.Entry(bar,textvariable=search,width=32);s.pack(side='left',padx=5);s.bind('<KeyRelease>',lambda e:refresh())
cols=('ID','Player','Team / Teams','Role','Batting Style','Bowling Style');table=ttk.Treeview(root,columns=cols,show='headings')
for col,w in zip(cols,(45,180,230,140,150,160)):table.heading(col,text=col);table.column(col,width=w,anchor='w')
table.pack(fill='both',expand=True,padx=15,pady=10);table.bind('<<TreeviewSelect>>',choose)
tk.Label(root,text='Names are Player of the Match recipients, not a complete roster. Team lists are candidate teams, not verified player-team assignments.',bg='#f3f6fa',fg='#555').pack(pady=5)
refresh();root.mainloop()
