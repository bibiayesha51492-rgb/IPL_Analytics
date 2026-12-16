import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import csv
from database import connect_db,create_database

def query_rows(sql):
    with connect_db() as c:return c.execute(sql).fetchall()
def refresh():
    for x in tree.get_children():tree.delete(x)
    mode=choice.get()
    if mode=='Team wins':
        rows=query_rows("SELECT winner,COUNT(*) AS n FROM matches WHERE winner IS NOT NULL AND TRIM(winner)<>'' GROUP BY winner ORDER BY n DESC")
        headers=('Team','Wins')
    elif mode=='Matches by season':
        rows=query_rows("SELECT COALESCE(season,SUBSTR(match_date,1,4)) AS s,COUNT(*) AS n FROM matches GROUP BY s ORDER BY s")
        headers=('Season','Matches')
    elif mode=='Most Player of the Match awards':
        rows=query_rows("SELECT player_of_match,COUNT(*) AS n FROM matches WHERE player_of_match IS NOT NULL AND TRIM(player_of_match)<>'' GROUP BY player_of_match ORDER BY n DESC LIMIT 20")
        headers=('Player','Awards')
    elif mode=='Matches by venue':
        rows=query_rows("SELECT CASE WHEN venue IS NULL OR TRIM(venue)='' THEN 'Venue not supplied' ELSE venue END AS v,COUNT(*) AS n FROM matches GROUP BY v ORDER BY n DESC LIMIT 30")
        headers=('Venue','Matches')
    else:
        rows=query_rows("SELECT team,COUNT(*) AS n FROM (SELECT team1 AS team FROM matches UNION ALL SELECT team2 AS team FROM matches) GROUP BY team ORDER BY n DESC")
        headers=('Team','Appearances')
    tree.delete(*tree.get_children());tree['columns']=headers
    for h in headers:tree.heading(h,text=h);tree.column(h,width=380,anchor='w')
    for r in rows:tree.insert('','end',values=tuple(r))
def export():
    p=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],initialfile='IPL_Analysis.csv')
    if not p:return
    with open(p,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(tree['columns']);w.writerows(tree.item(i,'values') for i in tree.get_children())
    messagebox.showinfo('Export','Current analysis exported as CSV.')
create_database();root=tk.Tk();root.title('IPL Match Analysis');root.geometry('850x600');root.configure(bg='#f3f6fa')
tk.Label(root,text='IPL DATA ANALYSIS',font=('Arial',21,'bold'),fg='#174f7c',bg='#f3f6fa').pack(pady=18)
bar=tk.Frame(root,bg='#f3f6fa');bar.pack(fill='x',padx=18,pady=8);tk.Label(bar,text='Analysis:',bg='#f3f6fa').pack(side='left')
choice=tk.StringVar(value='Team wins');combo=ttk.Combobox(bar,textvariable=choice,state='readonly',width=35,values=['Team wins','Team match appearances','Matches by season','Most Player of the Match awards','Matches by venue']);combo.pack(side='left',padx=8);combo.bind('<<ComboboxSelected>>',lambda e:refresh());tk.Button(bar,text='Refresh',command=refresh).pack(side='left',padx=5);tk.Button(bar,text='Export CSV',command=export).pack(side='right')
tree=ttk.Treeview(root,show='headings');tree.pack(fill='both',expand=True,padx=18,pady=12)
tk.Label(root,text='Analysis uses the match records currently stored in the database.',bg='#f3f6fa',fg='#555').pack(pady=5)
refresh();root.mainloop()
