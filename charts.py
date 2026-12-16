import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from datetime import datetime
import csv
from database import connect_db,create_database
from pathlib import Path
REPORTS=Path(__file__).resolve().parent/'reports'
def get_data(mode):
    with connect_db() as c:
        if mode=='Team wins':return c.execute("SELECT winner,COUNT(*) n FROM matches WHERE winner IS NOT NULL AND TRIM(winner)<>'' GROUP BY winner ORDER BY n DESC LIMIT 20").fetchall()
        if mode=='Matches by season':return c.execute("SELECT COALESCE(season,SUBSTR(match_date,1,4)) s,COUNT(*) n FROM matches GROUP BY s ORDER BY s").fetchall()
        return c.execute("SELECT team,COUNT(*) n FROM (SELECT team1 team FROM matches UNION ALL SELECT team2 team FROM matches) GROUP BY team ORDER BY n DESC").fetchall()
def draw():
    data=get_data(kind.get());canvas.delete('all')
    if not data:canvas.create_text(350,100,text='No data available',font=('Arial',14));return
    maxv=max(r[1] for r in data);w=max(canvas.winfo_width(),720);left=250 if kind.get()!='Matches by season' else 100;barmax=max(200,w-left-100);rowh=32
    canvas.configure(scrollregion=(0,0,w,max(420,len(data)*rowh+50)))
    for i,(label,value) in enumerate(data):
        y=22+i*rowh;bw=barmax*value/maxv
        canvas.create_text(left-12,y+10,text=str(label),anchor='e',font=('Arial',9))
        canvas.create_rectangle(left,y,left+bw,y+20,fill='#4b9bd3',outline='')
        canvas.create_text(left+bw+8,y+10,text=str(value),anchor='w',font=('Arial',9,'bold'))
def export_csv():
    data=get_data(kind.get());REPORTS.mkdir(exist_ok=True)
    p=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],initialfile='IPL_Chart_Data.csv')
    if not p:return
    with open(p,'w',newline='',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(['Category','Count']);w.writerows(data)
    messagebox.showinfo('Export','Chart data exported as CSV.')
def save_postscript():
    REPORTS.mkdir(exist_ok=True);p=REPORTS/('IPL_Chart_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.ps')
    canvas.postscript(file=str(p),colormode='color');messagebox.showinfo('Saved',f'Chart saved as PostScript:\n{p}')
create_database();root=tk.Tk();root.title('IPL Charts & Reports');root.geometry('950x680');root.configure(bg='#f3f6fa')
tk.Label(root,text='IPL PERFORMANCE CHARTS',font=('Arial',21,'bold'),fg='#174f7c',bg='#f3f6fa').pack(pady=14)
bar=tk.Frame(root,bg='#f3f6fa');bar.pack(fill='x',padx=15);tk.Label(bar,text='Chart:',bg='#f3f6fa').pack(side='left');kind=tk.StringVar(value='Team match appearances');cb=ttk.Combobox(bar,textvariable=kind,state='readonly',values=['Team match appearances','Team wins','Matches by season'],width=28);cb.pack(side='left',padx=6);cb.bind('<<ComboboxSelected>>',lambda e:draw());tk.Button(bar,text='Refresh',command=draw).pack(side='left',padx=4);tk.Button(bar,text='Export chart data (CSV)',command=export_csv).pack(side='right',padx=4);tk.Button(bar,text='Save chart (PS)',command=save_postscript).pack(side='right',padx=4)
frame=tk.Frame(root);frame.pack(fill='both',expand=True,padx=15,pady=12);canvas=tk.Canvas(frame,bg='white',highlightthickness=0);ys=ttk.Scrollbar(frame,orient='vertical',command=canvas.yview);canvas.configure(yscrollcommand=ys.set);ys.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True);canvas.bind('<Configure>',lambda e:draw())
tk.Label(root,text='Use Export chart data to open the underlying values in Excel.',bg='#f3f6fa',fg='#555').pack(pady=5)
draw();root.mainloop()
