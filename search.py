import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

from storage import load_lost_items, load_found_items, load_matches


def search_items(parent):
    window = tk.Toplevel(parent)
    window.title("Search Items and Possible Matches")
    window.geometry("900x760")
    window.resizable(True, True)
    window.configure(bg="#F2F5FA")

    tk.Label(
        window, text="SEARCH ITEMS & MATCHES",
        font=("Arial", 20, "bold"), bg="#F2F5FA", fg="#1E3A5F"
    ).pack(pady=12)

    search_frame = tk.Frame(window, bg="#F2F5FA")
    search_frame.pack(pady=5)
    tk.Label(
        search_frame, text="Enter Item Name, Category or Location:",
        font=("Arial", 11, "bold"), bg="#F2F5FA", fg="#1E3A5F"
    ).pack()
    search_entry = tk.Entry(search_frame, font=("Arial", 12), width=35)
    search_entry.pack(pady=5)

    container = tk.Frame(window, bg="#F2F5FA")
    container.pack(fill="both", expand=True, padx=15, pady=8)
    canvas = tk.Canvas(container, bg="#F2F5FA", highlightthickness=0)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)
    results = tk.Frame(canvas, bg="#F2F5FA")
    canvas_id = canvas.create_window((0, 0), window=results, anchor="nw")
    results.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda event: canvas.itemconfig(canvas_id, width=event.width))

    def add_image(frame, path):
        if path and os.path.isfile(path):
            try:
                img = Image.open(path).convert("RGB")
                img.thumbnail((125, 105))
                photo = ImageTk.PhotoImage(img)
                label = tk.Label(frame, image=photo, bg="white")
                label.image = photo
                label.pack(side="right", padx=8)
            except Exception:
                tk.Label(frame, text="Image unavailable", bg="white", fg="red").pack(side="right")

    def add_section_title(text):
        tk.Label(
            results, text=text, font=("Arial", 14, "bold"),
            bg="#F2F5FA", fg="#1E3A5F"
        ).pack(pady=(14, 7))

    def perform_search():
        keyword = search_entry.get().strip().lower()
        if not keyword:
            messagebox.showwarning("Empty Search", "Enter a search keyword.", parent=window)
            return

        for widget in results.winfo_children():
            widget.destroy()

        try:
            lost = load_lost_items()
            found = load_found_items()
            records = lost + found
            filtered = [
                item for item in records
                if keyword in item["name"].lower()
                or keyword in item["category"].lower()
                or keyword in item["location"].lower()
                or keyword in item["description"].lower()
            ]

            add_section_title(f"SEARCH RESULTS: {len(filtered)}")
            if not filtered:
                tk.Label(results, text="No matching records found.", bg="#F2F5FA").pack(pady=8)

            for number, item in enumerate(filtered, 1):
                card = tk.Frame(results, bg="white", bd=1, relief="solid")
                card.pack(fill="x", padx=8, pady=6)
                details = tk.Frame(card, bg="white")
                details.pack(side="left", fill="both", expand=True, padx=10, pady=8)
                tk.Label(
                    details, text=f"{number}. {item['name']}",
                    font=("Arial", 13, "bold"), bg="white", fg="#1E3A5F"
                ).pack(anchor="w")
                for label, value in [
                    ("Category", item["category"]), ("Description", item["description"]),
                    ("Location", item["location"]), ("Date", item["date"]),
                    ("Contact", item["contact"]), ("Status", item["status"])
                ]:
                    tk.Label(
                        details, text=f"{label}: {value}", bg="white",
                        font=("Arial", 9), wraplength=500, justify="left"
                    ).pack(anchor="w")
                add_image(card, item.get("image", ""))

            # Show stored AI matches that relate to the search keyword.
            all_matches = load_matches()
            matching_matches = [
                m for m in all_matches
                if keyword in str(m.get("Lost Item", "")).lower()
                or keyword in str(m.get("Found Item", "")).lower()
            ]

            add_section_title(f"POSSIBLE MATCHES: {len(matching_matches)}")
            if not matching_matches:
                tk.Label(
                    results, text="No saved possible matches for this keyword.",
                    bg="#F2F5FA", fg="#555555"
                ).pack(pady=8)

            for number, match in enumerate(
                sorted(matching_matches, key=lambda m: float(m.get("Overall Similarity") or 0), reverse=True), 1
            ):
                card = tk.Frame(results, bg="white", bd=1, relief="solid")
                card.pack(fill="x", padx=8, pady=7)
                tk.Label(
                    card, text=f"Possible Match {number} | {match.get('Match ID','')}",
                    font=("Arial", 12, "bold"), bg="white", fg="#1E3A5F"
                ).pack(pady=5)
                tk.Label(
                    card, text=f"Lost item: {match.get('Lost Item','')}   |   Found item: {match.get('Found Item','')}",
                    bg="white", font=("Arial", 10)
                ).pack(pady=2)

                scores = (
                    f"Image: {match.get('Image Similarity', 0)}%   "
                    f"Name: {match.get('Name Similarity', 0)}%   "
                    f"Category: {match.get('Category Similarity', 0)}%\n"
                    f"Description: {match.get('Description Similarity', 0)}%   "
                    f"Location: {match.get('Location Similarity', 0)}%"
                )
                tk.Label(card, text=scores, bg="white", font=("Arial", 9)).pack(pady=3)
                tk.Label(
                    card, text=f"OVERALL SIMILARITY: {match.get('Overall Similarity', 0)}%",
                    font=("Arial", 12, "bold"), bg="white", fg="#16803C"
                ).pack(pady=3)
                tk.Label(
                    card, text=f"Notification: {match.get('Notification Status','Pending')}  |  "
                    f"Verification: {match.get('Verification Status','Pending')}",
                    bg="white", font=("Arial", 9)
                ).pack(pady=3)

                image_row = tk.Frame(card, bg="white")
                image_row.pack(pady=5)
                add_image(image_row, str(match.get("Lost Image", "")))
                add_image(image_row, str(match.get("Found Image", "")))
                tk.Label(
                    card, text="Automated similarity is an estimate. Verify ownership before returning the item.",
                    bg="white", fg="#777777", font=("Arial", 9, "italic")
                ).pack(pady=5)

        except Exception as error:
            messagebox.showerror("Search Error", str(error), parent=window)

    tk.Button(
        window, text="Search", font=("Arial", 11, "bold"),
        bg="#1E3A5F", fg="white", width=15, command=perform_search
    ).pack(pady=5)

    def go_home():
        window.destroy()
        parent.deiconify()
        parent.lift()

    tk.Button(
        window, text="Back to Home", font=("Arial", 11, "bold"),
        bg="#D9E2F0", fg="#1E3A5F", width=15, command=go_home
    ).pack(pady=8)

    window.protocol("WM_DELETE_WINDOW", go_home)
    parent.withdraw()
    window.lift()
    window.focus_force()
