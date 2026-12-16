
import tkinter as tk
from lost_items import report_lost
from found_items import report_found
from view_items import view_lost, view_found
from search import search_items
from recovery import candidate_match_results, admin_claims

root = tk.Tk()
root.title("UniFind | Smart Campus Recovery Portal")
root.geometry("850x720")
root.resizable(False, False)
root.configure(bg="#F2F5FA")


def exit_application():
    root.destroy()


# Header section
header = tk.Frame(root, bg="#1E3A5F", height=150)
header.pack(fill="x")

tk.Label(
    header,
    text="UNIFIND",
    font=("Arial", 25, "bold"),
    bg="#1E3A5F",
    fg="white"
).pack(pady=(20, 3))

tk.Label(
    header,
    text="SMART CAMPUS RECOVERY PORTAL",
    font=("Arial", 15, "bold"),
    bg="#1E3A5F",
    fg="white"
).pack(pady=3)

tk.Label(
    header,
    text="Lost Something? Let's Help You Find It.",
    font=("Arial", 11),
    bg="#1E3A5F",
    fg="white"
).pack(pady=(3, 15))


# Welcome section
tk.Label(
    root,
    text="Welcome to UniFind",
    font=("Arial", 18, "bold"),
    bg="#F2F5FA",
    fg="#1E3A5F"
).pack(pady=(30, 5))

tk.Label(
    root,
    text="Choose an option to get started",
    font=("Arial", 11),
    bg="#F2F5FA",
    fg="#555555"
).pack(pady=5)


# Main button frame
button_frame = tk.Frame(root, bg="#F2F5FA")
button_frame.pack(pady=25)

# Make both columns equally wide
button_frame.grid_columnconfigure(0, weight=1)
button_frame.grid_columnconfigure(1, weight=1)


# Button arrangement: 4 rows x 2 columns
buttons = [
    ("Report Lost Item", "#2563EB", lambda: report_lost(root), 0, 0),
    ("Report Found Item", "#16A34A", lambda: report_found(root), 0, 1),

    ("View Lost Items", "#475569", lambda: view_lost(root), 1, 0),
    ("View Found Items", "#475569", lambda: view_found(root), 1, 1),

    ("Search Items", "#D97706", lambda: search_items(root), 2, 0),
    ("My Match Results", "#0F766E", lambda: candidate_match_results(root), 2, 1),

    ("Admin Claims", "#7C3AED", lambda: admin_claims(root), 3, 0),
    ("Exit Application", "#DC2626", exit_application, 3, 1),
]


# Create buttons
for label, color, command, row, col in buttons:
    tk.Button(
        button_frame,
        text=label,
        font=("Arial", 12, "bold"),
        bg=color,
        fg="white",
        width=25,
        height=2,
        command=command,
        cursor="hand2",
        relief="raised",
        bd=2
    ).grid(
        row=row,
        column=col,
        padx=15,
        pady=12,
        sticky="ew"
    )


# Footer section
tk.Label(
    root,
    text="UniFind | AI-Powered Lost & Found Recovery System",
    font=("Arial", 9),
    bg="#F2F5FA",
    fg="#777777"
).pack(side="bottom", pady=15)


root.mainloop()
