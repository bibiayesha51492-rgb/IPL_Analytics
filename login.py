import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import hashlib
import subprocess
import sys
from database import connect_db, create_database


def digest(password, salt=None):
    salt = salt or hashlib.sha256(str(__import__("time").time_ns()).encode()).hexdigest()[:32]
    value = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200000).hex()
    return f"pbkdf2$200000${salt}${value}"


def verify(stored, password):
    if stored.startswith("pbkdf2$"):
        try:
            _, iterations, salt, expected = stored.split("$", 3)
            actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iterations)).hex()
            return actual == expected
        except (ValueError, TypeError):
            return False
    # Support existing local databases using the older password formats.
    if stored.startswith("sha256$"):
        return stored == "sha256$" + hashlib.sha256(password.encode("utf-8")).hexdigest()
    return stored == password


def user_count():
    with connect_db() as conn:
        return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]


def open_dashboard():
    root.destroy()
    subprocess.Popen([sys.executable, str(Path(__file__).resolve().parent / "dashboard.py")],
                     cwd=str(Path(__file__).resolve().parent))


def create_first_admin():
    username = user.get().strip()
    new_password = password.get()
    confirmation = confirm.get()
    if not username:
        messagebox.showwarning("Account setup", "Enter an administrator username.", parent=root)
        return
    if len(new_password) < 8:
        messagebox.showwarning("Password too short", "Choose a password with at least 8 characters.", parent=root)
        return
    if new_password != confirmation:
        messagebox.showerror("Password mismatch", "The passwords do not match.", parent=root)
        return
    try:
        with connect_db() as conn:
            if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] != 0:
                messagebox.showerror("Setup unavailable", "An account already exists. Restart the application and log in.", parent=root)
                return
            conn.execute("INSERT INTO users(username,password) VALUES(?,?)",
                         (username, digest(new_password)))
        messagebox.showinfo("Account created", "Your administrator account has been created. You can now log in.", parent=root)
        show_login()
    except Exception as exc:
        messagebox.showerror("Account setup failed", str(exc), parent=root)


def login():
    username = user.get().strip()
    entered_password = password.get()
    if not username or not entered_password:
        messagebox.showwarning("Login", "Enter your username and password.", parent=root)
        return
    with connect_db() as conn:
        row = conn.execute("SELECT id,password FROM users WHERE username=?", (username,)).fetchone()
        valid = bool(row and verify(row["password"], entered_password))
        if valid and not row["password"].startswith("pbkdf2$"):
            conn.execute("UPDATE users SET password=? WHERE id=?", (digest(entered_password), row["id"]))
    if not valid:
        messagebox.showerror("Login failed", "Invalid username or password.", parent=root)
        return
    messagebox.showinfo("Welcome", "Login successful.", parent=root)
    open_dashboard()


def change_password():
    username = user.get().strip()
    old_password = password.get()
    if not username or not old_password:
        messagebox.showwarning("Change password", "Enter your username and current password first.", parent=root)
        return
    win = tk.Toplevel(root)
    win.title("Change Password")
    win.geometry("360x230")
    tk.Label(win, text="New password (at least 8 characters)").pack(pady=(18, 5))
    new_entry = tk.Entry(win, show="*", width=30)
    new_entry.pack()
    tk.Label(win, text="Confirm new password").pack(pady=(10, 5))
    confirm_entry = tk.Entry(win, show="*", width=30)
    confirm_entry.pack()

    def apply():
        new_password = new_entry.get()
        if len(new_password) < 8:
            messagebox.showwarning("Weak password", "Use at least 8 characters.", parent=win)
            return
        if new_password != confirm_entry.get():
            messagebox.showerror("Mismatch", "The passwords do not match.", parent=win)
            return
        with connect_db() as conn:
            row = conn.execute("SELECT id,password FROM users WHERE username=?", (username,)).fetchone()
            if not row or not verify(row["password"], old_password):
                messagebox.showerror("Error", "Current login details are incorrect.", parent=win)
                return
            conn.execute("UPDATE users SET password=? WHERE id=?", (digest(new_password), row["id"]))
        messagebox.showinfo("Updated", "Password changed.", parent=win)
        win.destroy()
        password.delete(0, "end")

    tk.Button(win, text="Update Password", command=apply).pack(pady=14)


def show_login():
    for widget in root.winfo_children():
        widget.destroy()
    tk.Label(root, text="IPL ANALYTICS", font=("Arial", 22, "bold"),
             fg="#155a96", bg="white").pack(pady=24)
    tk.Label(root, text="Username", bg="white").pack()
    global user, password
    user = tk.Entry(root, width=30)
    user.pack(pady=5)
    tk.Label(root, text="Password", bg="white").pack()
    password = tk.Entry(root, width=30, show="*")
    password.pack(pady=5)
    tk.Button(root, text="Login", width=18, command=login,
              bg="#1769aa", fg="white").pack(pady=14)
    tk.Button(root, text="Change Password", command=change_password).pack(pady=2)
    user.focus_set()


def show_first_admin_setup():
    for widget in root.winfo_children():
        widget.destroy()
    tk.Label(root, text="CREATE ADMINISTRATOR ACCOUNT", font=("Arial", 16, "bold"),
             fg="#155a96", bg="white").pack(pady=(22, 14))
    tk.Label(root, text="This is the first run. Create your own login details.", bg="white").pack(pady=4)
    tk.Label(root, text="Administrator username", bg="white").pack()
    global user, password, confirm
    user = tk.Entry(root, width=30)
    user.pack(pady=4)
    tk.Label(root, text="Password (at least 8 characters)", bg="white").pack()
    password = tk.Entry(root, width=30, show="*")
    password.pack(pady=4)
    tk.Label(root, text="Confirm password", bg="white").pack()
    confirm = tk.Entry(root, width=30, show="*")
    confirm.pack(pady=4)
    tk.Button(root, text="Create Administrator Account", command=create_first_admin,
              bg="#1769aa", fg="white").pack(pady=14)
    user.focus_set()


create_database()
root = tk.Tk()
root.title("IPL Analytics Login")
root.geometry("440x370")
root.configure(bg="white")
if user_count() == 0:
    show_first_admin_setup()
else:
    show_login()
root.mainloop()
