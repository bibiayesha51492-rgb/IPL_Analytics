import tkinter as tk
import subprocess,sys
from pathlib import Path
from database import create_database
BASE=Path(__file__).resolve().parent
def launch_login():
    subprocess.Popen([sys.executable,str(BASE/'login.py')],cwd=str(BASE))
create_database()
root=tk.Tk();root.title('IPL Cricket Analytics System');root.geometry('560x330');root.configure(bg='#eef3f8')
tk.Label(root,text='IPL CRICKET ANALYTICS SYSTEM',font=('Arial',21,'bold'),fg='#123456',bg='#eef3f8').pack(pady=(48,12))
tk.Label(root,text='Cricket Data Management and Analysis | 2008–2018',font=('Arial',11),bg='#eef3f8').pack(pady=6)
tk.Button(root,text='Login and Open Dashboard',font=('Arial',12,'bold'),width=28,height=2,bg='#1769aa',fg='white',command=launch_login).pack(pady=30)
tk.Label(root,text='Python • Tkinter • SQLite • Excel',font=('Arial',9),fg='#596579',bg='#eef3f8').pack(side='bottom',pady=18)
root.mainloop()
