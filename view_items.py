import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

from storage import load_lost_items, load_found_items


def show_items(parent, title, records):
    window = tk.Toplevel(parent)
    window.title(title)
    window.geometry("750x650")
    window.configure(bg="#F2F5FA")
    window.resizable(True, True)

    tk.Label(
        window, text=title.upper(), font=("Arial", 20, "bold"),
        bg="#F2F5FA", fg="#1E3A5F"
    ).pack(pady=15)

    container = tk.Frame(window, bg="#F2F5FA")
    container.pack(fill="both", expand=True, padx=15, pady=5)
    canvas = tk.Canvas(container, bg="#F2F5FA", highlightthickness=0)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)
    records_frame = tk.Frame(canvas, bg="#F2F5FA")
    canvas_id = canvas.create_window((0, 0), window=records_frame, anchor="nw")
    records_frame.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda event: canvas.itemconfig(canvas_id, width=event.width))

    if not records:
        tk.Label(records_frame, text="No records available.", font=("Arial", 14), bg="#F2F5FA").pack(pady=30)

    for index, item in enumerate(records, 1):
        card = tk.Frame(records_frame, bg="white", bd=1, relief="solid")
        card.pack(fill="x", padx=10, pady=8)
        details = tk.Frame(card, bg="white")
        details.pack(side="left", fill="both", expand=True, padx=12, pady=10)
        tk.Label(
            details, text=f"Item {index}: {item['name']}",
            font=("Arial", 14, "bold"), bg="white", fg="#1E3A5F"
        ).pack(anchor="w", pady=4)

        for label, value in [
            ("Category", item["category"]), ("Description", item["description"]),
            ("Location", item["location"]), ("Date", item["date"]),
            ("Contact", item["contact"]), ("Status", item["status"])
        ]:
            tk.Label(
                details, text=f"{label}: {value}", font=("Arial", 10),
                bg="white", fg="#333333", wraplength=430, justify="left"
            ).pack(anchor="w", pady=2)

        image_path = item.get("image", "")
        if image_path and os.path.isfile(image_path):
            try:
                img = Image.open(image_path).convert("RGB")
                img.thumbnail((150, 130))
                photo = ImageTk.PhotoImage(img)
                image_label = tk.Label(card, image=photo, bg="white")
                image_label.image = photo
                image_label.pack(side="right", padx=12, pady=10)
            except Exception:
                tk.Label(card, text="Picture unavailable", bg="white", fg="red").pack(side="right")
        elif image_path:
            tk.Label(card, text="Picture not found", bg="white", fg="red").pack(side="right")

    def go_home():
        window.destroy()
        parent.deiconify()
        parent.lift()

    tk.Button(
        window, text="Back to Home", font=("Arial", 11, "bold"),
        bg="#1E3A5F", fg="white", width=18, command=go_home
    ).pack(pady=12)

    window.protocol("WM_DELETE_WINDOW", go_home)
    parent.withdraw()
    window.lift()
    window.focus_force()


def view_lost(parent):
    try:
        show_items(parent, "View Lost Items", load_lost_items())
    except Exception as error:
        messagebox.showerror("Error", f"Unable to load lost items.\n{error}", parent=parent)


def view_found(parent):
    try:
        show_items(parent, "View Found Items", load_found_items())
    except Exception as error:
        messagebox.showerror("Error", f"Unable to load found items.\n{error}", parent=parent)
