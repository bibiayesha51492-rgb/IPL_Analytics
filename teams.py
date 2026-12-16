
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from PIL import Image, ImageTk
from database import connect_db, create_database

BASE = Path(__file__).resolve().parent
IMAGE_DIR = BASE / "images"

TEAM_LOGOS = {
    "Chennai Super Kings": "chennai.png",
    "Delhi Capitals": "delhi capital.png",
    "Delhi Daredevils": "delhi capital.png",
    "Gujarat Titans": "Gujarat-Titans.png",
    "Gujarat Lions": "gujarat-lions.png",
    "Kolkata Knight Riders": "kkr.png",
    "Lucknow Super Giants": "luck.png",
    "Mumbai Indians": "mumbai_indias.png",
    "Punjab Kings": "Punjab-Kings.PNG",
    "Kings XI Punjab": "Punjab-Kings.PNG",
    "Rajasthan Royals": "RR.PNG",
    "Royal Challengers Bangalore": "RCB.png",
    "Royal Challengers Bengaluru": "RCB.png",
    "Sunrisers Hyderabad": "sun.png",
    "Deccan Chargers": "deccan.png",
    "Kochi Tuskers Kerala": "kerala.png",
    "Rising Pune Supergiants": "supergaints.png",
    "Rising Pune Supergiant": "supergaints.png",
    "Pune Warriors India": "Pune-Warriors-India-logo.png",
}


def get_logo(team_name):
    filename = TEAM_LOGOS.get(team_name.strip())

    if not filename:
        return None

    path = IMAGE_DIR / filename
    return path if path.is_file() else None


def refresh(tree, search=""):
    for item in tree.get_children():
        tree.delete(item)

    with connect_db() as conn:
        rows = conn.execute(
            """SELECT id, team_name, captain, coach, home_ground
               FROM teams
               WHERE team_name LIKE ?
               ORDER BY team_name""",
            (f"%{search}%",)
        ).fetchall()

    for row in rows:
        logo = get_logo(row["team_name"])

        tree.insert(
            "",
            "end",
            values=(
                row["id"],
                row["team_name"],
                row["captain"],
                row["coach"],
                row["home_ground"],
                logo.name if logo else "Not available"
            )
        )


def save():
    name = team.get().strip()

    if not name:
        messagebox.showwarning("Required", "Enter a team name.")
        return

    logo = get_logo(name)
    logo_path = f"images/{logo.name}" if logo else ""

    try:
        with connect_db() as conn:
            if selected_id.get():
                conn.execute(
                    """UPDATE teams
                       SET team_name=?, captain=?, coach=?,
                           home_ground=?, logo_path=?
                       WHERE id=?""",
                    (
                        name, cap.get().strip(),
                        coach.get().strip(),
                        ground.get().strip(),
                        logo_path, selected_id.get()
                    )
                )
            else:
                conn.execute(
                    """INSERT INTO teams
                       (team_name, captain, coach, home_ground, logo_path)
                       VALUES (?, ?, ?, ?, ?)""",
                    (
                        name, cap.get().strip(),
                        coach.get().strip(),
                        ground.get().strip(), logo_path
                    )
                )

        clear()
        refresh(table, query.get())
        messagebox.showinfo("Success", "Team saved successfully.")

    except Exception as error:
        messagebox.showerror("Save failed", str(error))


def clear():
    selected_id.set("")
    logo_preview.configure(
        image="", text="Select a team to preview its logo"
    )

    for entry in (team, cap, coach, ground):
        entry.delete(0, "end")


def show_logo(team_name):
    global logo_image

    logo_preview.configure(image="", text="No logo available")
    logo_image = None

    path = get_logo(team_name)

    if not path:
        return

    try:
        with Image.open(path) as original:
            original.load()
            img = original.convert("RGBA")
            img.thumbnail((150, 120))
            logo_image = ImageTk.PhotoImage(img)

        logo_preview.configure(image=logo_image, text="")

    except Exception as error:
        logo_preview.configure(text=f"Image error: {error}")


def choose(event=None):
    item = table.focus()

    if not item:
        return

    values = table.item(item, "values")
    selected_id.set(values[0])

    for entry, value in zip(
        (team, cap, coach, ground), values[1:5]
    ):
        entry.delete(0, "end")
        entry.insert(0, value or "")

    show_logo(values[1])


def delete():
    if not selected_id.get():
        messagebox.showinfo(
            "Select team", "Select a team row first."
        )
        return

    if messagebox.askyesno(
        "Confirm", "Delete the selected team?"
    ):
        try:
            with connect_db() as conn:
                conn.execute(
                    "DELETE FROM teams WHERE id=?",
                    (selected_id.get(),)
                )

            clear()
            refresh(table, query.get())

        except Exception as error:
            messagebox.showerror("Delete failed", str(error))


# Main application
create_database()

root = tk.Tk()
root.title("IPL Teams Management")
root.geometry("1100x720")
root.configure(bg="#f3f6fa")

logo_image = None

tk.Label(
    root,
    text="IPL TEAMS MANAGEMENT",
    font=("Arial", 20, "bold"),
    bg="#f3f6fa",
    fg="#174f7c"
).pack(pady=12)

form = tk.Frame(root, bg="white", padx=12, pady=10)
form.pack(fill="x", padx=16)

selected_id = tk.StringVar()

for index, (label, varname) in enumerate([
    ("Team Name", "team"),
    ("Captain", "cap"),
    ("Coach", "coach"),
    ("Home Ground", "ground")
]):
    tk.Label(form, text=label, bg="white").grid(
        row=0, column=index, sticky="w", padx=5
    )

    entry = tk.Entry(form, width=22)
    entry.grid(row=1, column=index, padx=5, pady=5)
    globals()[varname] = entry

buttons = tk.Frame(root, bg="#f3f6fa")
buttons.pack(pady=8)

for text, command in [
    ("Save / Update", save),
    ("Clear", clear),
    ("Delete Selected", delete)
]:
    tk.Button(
        buttons, text=text, command=command,
        bg="#1769aa", fg="white", padx=10
    ).pack(side="left", padx=5)

searchbar = tk.Frame(root, bg="#f3f6fa")
searchbar.pack(fill="x", padx=18, pady=5)

tk.Label(searchbar, text="Search team:", bg="#f3f6fa").pack(side="left")

query = tk.StringVar()
search_entry = tk.Entry(
    searchbar, textvariable=query, width=30
)
search_entry.pack(side="left", padx=6)

columns = ("ID", "Team", "Captain", "Coach", "Home Ground", "Logo")
table = ttk.Treeview(
    root, columns=columns, show="headings", height=17
)

for column, width in zip(
    columns, (50, 190, 150, 150, 230, 200)
):
    table.heading(column, text=column)
    table.column(column, width=width, anchor="w")

table.pack(fill="both", expand=True, padx=16, pady=8)
table.bind("<<TreeviewSelect>>", choose)

search_entry.bind(
    "<KeyRelease>",
    lambda event: refresh(table, query.get())
)

logo_preview = tk.Label(
    root, text="Select a team to preview its logo",
    bg="#f3f6fa", fg="#555"
)
logo_preview.pack(pady=8)

tk.Label(
    root,
    text="Current and historical IPL team logos are supported.",
    bg="#f3f6fa", fg="#555"
).pack(pady=6)

refresh(table)
root.mainloop()
