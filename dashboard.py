import tkinter as tk,subprocess,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
def open_module(file): subprocess.Popen([sys.executable,str(BASE/file)],cwd=str(BASE))
root=tk.Tk(); root.title('IPL Analytics Dashboard'); root.geometry('620x560'); root.configure(bg='#eef3f8')
tk.Label(root,text='IPL ANALYTICS DASHBOARD',font=('Arial',21,'bold'),fg='#123456',bg='#eef3f8').pack(pady=25)
tk.Label(root,text='Manage historical IPL data and explore performance',bg='#eef3f8').pack(pady=4)
for label,file in [('Teams Management','teams.py'),('Players Management','players.py'),('Matches Management','matches.py'),('Statistics','stats.py'),('Analysis','analysis.py'),('Charts & Reports','charts.py'),('Export Excel / PDF Reports','report_export.py')]:
 tk.Button(root,text=label,width=30,height=2,bg='#1769aa',fg='white',font=('Arial',11,'bold'),command=lambda f=file:open_module(f)).pack(pady=7)
root.mainloop()
