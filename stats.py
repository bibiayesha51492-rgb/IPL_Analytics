import tkinter as tk
from tkinter import ttk,messagebox
from database import connect_db,create_database

def load_stats():
    with connect_db() as c:
        total=c.execute('SELECT COUNT(*) FROM matches').fetchone()[0]
        completed=c.execute("SELECT COUNT(*) FROM matches WHERE winner IS NOT NULL AND TRIM(winner)<>''").fetchone()[0]
        teams=c.execute('SELECT COUNT(*) FROM teams').fetchone()[0]
        players=c.execute('SELECT COUNT(*) FROM players').fetchone()[0]
        seasons=c.execute("SELECT COUNT(DISTINCT season) FROM matches WHERE season IS NOT NULL AND season<>''").fetchone()[0]
        top=c.execute("SELECT winner,COUNT(*) n FROM matches WHERE winner IS NOT NULL AND TRIM(winner)<>'' GROUP BY winner ORDER BY n DESC LIMIT 1").fetchone()
        pom=c.execute("SELECT player_of_match,COUNT(*) n FROM matches WHERE player_of_match IS NOT NULL AND TRIM(player_of_match)<>'' GROUP BY player_of_match ORDER BY n DESC LIMIT 1").fetchone()
    for w in cards.winfo_children():w.destroy()
    values=[('Teams',teams),('Players in database',players),('Matches',total),('Matches with a winner',completed),('Seasons covered',seasons),('No result / winner missing',total-completed)]
    for i,(label,val) in enumerate(values):
        box=tk.Frame(cards,bg='white',padx=20,pady=18,highlightbackground='#d4deea',highlightthickness=1);box.grid(row=i//3,column=i%3,padx=8,pady=8,sticky='nsew')
        tk.Label(box,text=str(val),font=('Arial',24,'bold'),fg='#1769aa',bg='white').pack();tk.Label(box,text=label,font=('Arial',10),bg='white').pack()
    tk.Label(details,text=f"Most wins: {top['winner']} ({top['n']})" if top else 'Most wins: not available',font=('Arial',12,'bold'),bg='#f3f6fa').pack(pady=8)
    tk.Label(details,text=f"Most Player of the Match awards: {pom['player_of_match']} ({pom['n']})" if pom else 'Player of the Match data: not available',font=('Arial',11),bg='#f3f6fa').pack(pady=4)
create_database();root=tk.Tk();root.title('IPL Statistics');root.geometry('850x470');root.configure(bg='#f3f6fa')
tk.Label(root,text='IPL STATISTICS OVERVIEW',font=('Arial',21,'bold'),fg='#174f7c',bg='#f3f6fa').pack(pady=20)
cards=tk.Frame(root,bg='#f3f6fa');cards.pack(fill='x',padx=12);details=tk.Frame(root,bg='#f3f6fa');details.pack(fill='x',pady=12)
tk.Button(root,text='Refresh Statistics',command=load_stats,bg='#1769aa',fg='white').pack(pady=12)
load_stats();root.mainloop()
