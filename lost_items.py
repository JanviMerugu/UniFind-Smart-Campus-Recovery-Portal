import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
import os
import shutil
import uuid
import re
from datetime import datetime

from storage import save_lost_item, BASE_DIR
from matching import process_all_matches


def report_lost(parent):
    window = tk.Toplevel(parent)
    window.title("Report Lost Item")
    window.geometry("570x810")
    window.resizable(False, False)
    window.configure(bg="#F2F5FA")

    selected_image = {"path": ""}
    preview_image = {"photo": None}
    entries = {}

    tk.Label(
        window, text="REPORT LOST ITEM", font=("Arial", 20, "bold"),
        bg="#F2F5FA", fg="#1E3A5F"
    ).pack(pady=15)

    form = tk.Frame(window, bg="#F2F5FA")
    form.pack(pady=5)

    fields = [
        "Item Name", "Category", "Description", "Lost Location",
        "Lost Date", "Contact Number", "Email Address"
    ]
    for i, field in enumerate(fields):
        tk.Label(
            form, text=field + ":", font=("Arial", 10, "bold"),
            bg="#F2F5FA", fg="#1E3A5F", width=18, anchor="w"
        ).grid(row=i, column=0, padx=10, pady=6)
        entry = tk.Entry(form, font=("Arial", 10), width=30)
        entry.grid(row=i, column=1, padx=10, pady=6)
        entries[field] = entry

    image_label = tk.Label(
        window, text="No picture selected", font=("Arial", 10),
        bg="#F2F5FA", fg="#555555", width=25, height=4
    )
    image_label.pack(pady=5)

    def upload_picture():
        path = filedialog.askopenfilename(
            parent=window, title="Select Lost Item Picture",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        if not path:
            return
        try:
            img = Image.open(path)
            img.thumbnail((130, 100))
            photo = ImageTk.PhotoImage(img)
            image_label.configure(image=photo, text="")
            preview_image["photo"] = photo
            selected_image["path"] = path
        except Exception as error:
            messagebox.showerror("Picture Error", str(error), parent=window)

    tk.Button(
        window, text="Upload Picture", font=("Arial", 10, "bold"),
        bg="#D9E2F0", fg="#1E3A5F", width=18, command=upload_picture
    ).pack(pady=4)

    def clear_form():
        for entry in entries.values():
            entry.delete(0, tk.END)
        selected_image["path"] = ""
        preview_image["photo"] = None
        image_label.configure(image="", text="No picture selected")

    def submit_item():
        values = {key: entry.get().strip() for key, entry in entries.items()}
        required = [values[k] for k in fields]
        if not all(required) or not selected_image["path"]:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields and upload an item picture.",
                parent=window
            )
            return

        contact = values["Contact Number"]
        email = values["Email Address"]
        date = values["Lost Date"]

        if not re.fullmatch(r"[0-9]{10}", contact):
            messagebox.showwarning("Invalid Contact", "Enter a valid 10-digit contact number.", parent=window)
            return
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            messagebox.showwarning("Invalid Email", "Enter a valid email address.", parent=window)
            return
        try:
            datetime.strptime(date, "%d-%m-%Y")
        except ValueError:
            messagebox.showwarning("Invalid Date", "Enter date in DD-MM-YYYY format.", parent=window)
            return

        try:
            image_dir = os.path.join(BASE_DIR, "images")
            os.makedirs(image_dir, exist_ok=True)
            extension = os.path.splitext(selected_image["path"])[1]
            image_path = os.path.join(image_dir, uuid.uuid4().hex + extension)
            shutil.copy2(selected_image["path"], image_path)

            item = {
                "name": values["Item Name"],
                "category": values["Category"],
                "description": values["Description"],
                "location": values["Lost Location"],
                "date": date,
                "contact": contact,
                "email": email,
                "status": "Lost",
                "image": image_path
            }
            save_lost_item(item)

            match_message = ""
            try:
                matches = process_all_matches()
                match_message = (
                    f"\n{len(matches)} possible match(es) currently found."
                    if matches else "\nNo possible match found yet."
                )
            except Exception as error:
                match_message = f"\nMatching will be retried later. Details: {error}"

            messagebox.showinfo(
                "Success", "Lost item reported successfully!" + match_message,
                parent=window
            )
            clear_form()
        except Exception as error:
            messagebox.showerror("Storage Error", str(error), parent=window)

    def go_home():
        window.destroy()
        parent.deiconify()
        parent.lift()

    tk.Button(
        window, text="Submit", font=("Arial", 11, "bold"),
        bg="#1E3A5F", fg="white", width=15, command=submit_item
    ).pack(pady=6)
    tk.Button(
        window, text="Clear", font=("Arial", 11, "bold"),
        bg="#D9E2F0", fg="#1E3A5F", width=15, command=clear_form
    ).pack(pady=4)
    tk.Button(
        window, text="Back to Home", font=("Arial", 11, "bold"),
        bg="#1E3A5F", fg="white", width=15, command=go_home
    ).pack(pady=6)

    window.protocol("WM_DELETE_WINDOW", go_home)
    parent.withdraw()
    window.lift()
    window.focus_force()
