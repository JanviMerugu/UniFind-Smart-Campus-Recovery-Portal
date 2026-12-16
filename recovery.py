import os
import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime

from storage import (
    load_matches, load_lost_items, load_found_items, load_claims,
    save_claim, update_claim, mark_found_item_returned
)

BG = "#F2F5FA"
NAVY = "#1E3A5F"
GREEN = "#16803C"


def candidate_match_results(parent):
    """Let a candidate find matches using the contact/email they entered when reporting lost."""
    contact = simpledialog.askstring(
        "Find My Matches",
        "Enter the 10-digit contact number used in your lost report:",
        parent=parent
    )
    if not contact:
        return

    email = simpledialog.askstring(
        "Verify Your Report",
        "Enter the email address used in your lost report:",
        parent=parent
    )
    if not email:
        return

    lost_records = load_lost_items()
    owned_lost = [
        item for item in lost_records
        if item.get("contact", "").strip() == contact.strip()
        and item.get("email", "").strip().lower() == email.strip().lower()
    ]
    if not owned_lost:
        messagebox.showwarning(
"No Report Found",
"No lost-item report matched both details. Check the contact number and email address.",
parent=parent
        )
        return

    lost_ids = {item.get("record_id", "") for item in owned_lost}
    matches = [
        match for match in load_matches()
        if str(match.get("Lost Record ID", "")) in lost_ids
    ]
    matches.sort(
        key=lambda match: float(match.get("Overall Similarity") or 0),
        reverse=True
    )

    win = tk.Toplevel(parent)
    win.title("My Match Results - UniFind")
    win.geometry("900x700")
    win.configure(bg=BG)

    tk.Label(
        win,
        text="MY MATCH RESULTS",
        font=("Arial", 20, "bold"),
        bg=BG,
        fg=NAVY
    ).pack(pady=12)
    tk.Label(
        win,
        text="Possible matches for your lost-item reports",
        font=("Arial", 10),
        bg=BG,
        fg="#555"
    ).pack()

    outer = tk.Frame(win, bg=BG)
    outer.pack(fill="both", expand=True, padx=12, pady=10)
    canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
    scrollbar = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    content = tk.Frame(canvas, bg=BG)
    content.bind(
        "<Configure>",
        lambda event: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=content, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    if not matches:
        tk.Label(
content,
text="No possible matches have been found yet.",
font=("Arial", 12),
bg=BG
        ).pack(pady=30)

    found_by_id = {
        item.get("record_id", ""): item
        for item in load_found_items()
    }
    claims = load_claims()

    for index, match in enumerate(matches, 1):
        card = tk.Frame(content, bg="white", bd=1, relief="solid")
        card.pack(fill="x", padx=8, pady=8)
        found = found_by_id.get(str(match.get("Found Record ID", "")), {})

        tk.Label(
            card,
            text=f"Possible Match {index}: {match.get('Found Item', '')}",
            font=("Arial", 14, "bold"),
            bg="white",
            fg=NAVY
        ).pack(anchor="w", padx=12, pady=(10, 4))
        tk.Label(
            card,
            text=f"Your lost item: {match.get('Lost Item', '')}",
            font=("Arial", 10),
            bg="white"
        ).pack(anchor="w", padx=12)
        tk.Label(
            card,
            text=(
                f"Found location: {found.get('location', 'Not available')}   |   "
                f"Found date: {found.get('date', 'Not available')}"
            ),
            font=("Arial", 10),
            bg="white"
        ).pack(anchor="w", padx=12, pady=3)
        tk.Label(
            card,
            text=f"Overall similarity: {match.get('Overall Similarity', 0)}%",
            font=("Arial", 12, "bold"),
            bg="white",
            fg=GREEN
        ).pack(anchor="w", padx=12, pady=3)
        tk.Label(
            card,
            text=(
                f"Image similarity: {match.get('Image Similarity', 0)}%  |  "
                "Text details are also compared."
            ),
            font=("Arial", 9),
            bg="white",
            fg="#555"
        ).pack(anchor="w", padx=12)
        tk.Label(
            card,
            text=f"Match ID: {match.get('Match ID', '')}",
            font=("Arial", 8),
            bg="white",
            fg="#777"
        ).pack(anchor="w", padx=12, pady=3)

        existing = [
            claim for claim in claims
            if str(claim.get("Match ID")) == str(match.get("Match ID"))
        ]
        if existing:
            latest = existing[-1]
            status = (
                f"Claim status: {latest.get('Admin Decision', 'Pending')} | "
                f"Return status: {latest.get('Return Status', 'Not Returned')}"
            )
            tk.Label(
                card,
                text=status,
                font=("Arial", 10, "bold"),
                bg="white",
                fg="#9A6700"
            ).pack(anchor="w", padx=12, pady=5)
            tk.Label(
                card,
                text="A claim has already been submitted for this match.",
                font=("Arial", 9),
                bg="white",
                fg="#666"
            ).pack(anchor="w", padx=12, pady=(0, 10))
        elif str(match.get("Verification Status", "")).lower() == "returned":
            tk.Label(
                card,
                text="This item has already been returned.",
                bg="white",
                fg=GREEN
            ).pack(anchor="w", padx=12, pady=8)
        else:
            lost_for_match = next(
                (
                    item for item in owned_lost
                    if str(item.get("record_id", "")) ==
                    str(match.get("Lost Record ID", ""))
                ),
                owned_lost[0]
            )

            def submit_claim(m=match, lost=lost_for_match):
                claim_win = tk.Toplevel(win)
                claim_win.title("Submit Item Claim")
                claim_win.geometry("520x420")
                claim_win.configure(bg=BG)
                tk.Label(
                    claim_win,
                    text="CLAIM THIS ITEM",
                    font=("Arial", 17, "bold"),
                    bg=BG,
                    fg=NAVY
                ).pack(pady=12)
                tk.Label(claim_win, text="Candidate name:", bg=BG).pack()
                name_entry = tk.Entry(claim_win, width=48)
                name_entry.pack(pady=4)
                tk.Label(
                    claim_win,
                    text="Describe a private identifying feature or proof of ownership:",
                    bg=BG,
                    wraplength=460
                ).pack(pady=(8, 2))
                proof = tk.Text(claim_win, width=55, height=7)
                proof.pack(pady=5)
                tk.Label(
                    claim_win,
                    text="Do not disclose passwords or sensitive personal information.",
                    bg=BG,
                    fg="#777",
                    font=("Arial", 8)
                ).pack()

                def submit():
                    candidate_name = name_entry.get().strip()
                    ownership_proof = proof.get("1.0", "end").strip()
                    if not candidate_name or len(ownership_proof) < 10:
                        messagebox.showwarning(
                            "More Details Needed",
                            "Enter your name and at least 10 characters describing proof of ownership.",
                            parent=claim_win
                        )
                        return

                    new_claims = load_claims()
                    if any(
                        str(claim.get("Match ID")) == str(m.get("Match ID"))
                        and str(claim.get("Admin Decision")) != "Rejected"
                        for claim in new_claims
                    ):
                        messagebox.showwarning(
                            "Already Claimed",
                            "A claim already exists for this match.",
                            parent=claim_win
                        )
                        claim_win.destroy()
                        return

                    claim_id = save_claim({
                        "Match ID": m.get("Match ID", ""),
                        "Lost Record ID": m.get("Lost Record ID", ""),
                        "Found Record ID": m.get("Found Record ID", ""),
                        "Candidate Name": candidate_name,
                        "Candidate Contact": lost.get("contact", ""),
                        "Candidate Email": lost.get("email", ""),
                        "Ownership Proof": ownership_proof
                    })
                    messagebox.showinfo(
                        "Claim Submitted",
                        (
                            f"Your claim was submitted successfully.\n"
                            f"Claim ID: {claim_id}\n"
                            "The administrator must verify your ownership before collection."
                        ),
                        parent=claim_win
                    )
                    claim_win.destroy()
                    win.destroy()
                    candidate_match_results(parent)

                tk.Button(
                    claim_win,
                    text="Submit Claim",
                    command=submit,
                    bg=NAVY,
                    fg="white",
                    width=18
                ).pack(pady=12)

            tk.Button(
                card,
                text="This Is My Item",
                command=submit_claim,
                bg=NAVY,
                fg="white",
                font=("Arial", 10, "bold")
            ).pack(anchor="w", padx=12, pady=10)

    tk.Button(
        win,
        text="Close",
        command=win.destroy,
        bg=NAVY,
        fg="white",
        width=15
    ).pack(pady=10)


def admin_claims(parent):
    password = simpledialog.askstring("Admin Verification", "Enter admin password:",
                                      show="*", parent=parent)
    if password is None:
        return
    expected = os.environ.get("UNIFIND_ADMIN_PASSWORD", "admin123")
    if password != expected:
        messagebox.showerror("Access Denied", "Incorrect admin password.", parent=parent)
        return

    win = tk.Toplevel(parent)
    win.title("Admin - Claim Verification")
    win.geometry("1000x740")
    win.configure(bg=BG)
    tk.Label(win, text="ADMIN CLAIM VERIFICATION", font=("Arial", 20, "bold"),
             bg=BG, fg=NAVY).pack(pady=12)

    outer = tk.Frame(win, bg=BG)
    outer.pack(fill="both", expand=True, padx=12, pady=8)
    canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
    scrollbar = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    content = tk.Frame(canvas, bg=BG)
    content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=content, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    claims = load_claims()
    if not claims:
        tk.Label(content, text="No claims submitted yet.", bg=BG,
                 font=("Arial", 12)).pack(pady=30)

    def refresh():
        win.destroy()
        admin_claims(parent)

    for claim in claims:
        card = tk.Frame(content, bg="white", bd=1, relief="solid")
        card.pack(fill="x", padx=8, pady=8)
        tk.Label(card, text=f"{claim.get('Claim ID')} | {claim.get('Candidate Name')}",
                 font=("Arial", 13, "bold"), bg="white", fg=NAVY).pack(anchor="w", padx=12, pady=6)
        for label, key in [
            ("Match ID", "Match ID"), ("Lost Record ID", "Lost Record ID"),
            ("Found Record ID", "Found Record ID"), ("Contact", "Candidate Contact"),
            ("Email", "Candidate Email"), ("Submitted", "Claim Date"),
            ("Decision", "Admin Decision"), ("Return status", "Return Status")
        ]:
            tk.Label(card, text=f"{label}: {claim.get(key, '')}", bg="white",
                     font=("Arial", 9)).pack(anchor="w", padx=12)
        tk.Label(card, text="Candidate's ownership explanation:", bg="white",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=12, pady=(6, 0))
        tk.Label(card, text=str(claim.get("Ownership Proof", "")), bg="white",
                 font=("Arial", 9), wraplength=900, justify="left").pack(anchor="w", padx=12)
        tk.Label(card, text=f"Admin remarks: {claim.get('Admin Remarks', '')}",
                 bg="white", font=("Arial", 9), wraplength=900).pack(anchor="w", padx=12, pady=4)

        decision = str(claim.get("Admin Decision", "Pending"))
        return_status = str(claim.get("Return Status", "Not Returned"))
        claim_id = str(claim.get("Claim ID", ""))
        found_id = str(claim.get("Found Record ID", ""))

        if decision == "Pending":
            actions = tk.Frame(card, bg="white")
            actions.pack(anchor="w", padx=12, pady=8)

            def approve(cid=claim_id):
                remarks = simpledialog.askstring("Admin Remarks", "Optional approval remarks:",
                                                  parent=win) or "Ownership verified by admin."
                update_claim(cid, "Approved", remarks)
                messagebox.showinfo("Approved", "Claim approved. Mark it Returned after handover.", parent=win)
                refresh()

            def reject(cid=claim_id):
                remarks = simpledialog.askstring("Rejection Reason", "Enter reason for rejection:",
                                                 parent=win)
                if remarks is None:
                    return
                update_claim(cid, "Rejected", remarks)
                messagebox.showinfo("Rejected", "Claim rejected.", parent=win)
                refresh()

            tk.Button(actions, text="Approve Claim", command=approve,
                      bg="#16803C", fg="white").pack(side="left", padx=4)
            tk.Button(actions, text="Reject Claim", command=reject,
                      bg="#DC2626", fg="white").pack(side="left", padx=4)
        elif decision == "Approved" and return_status != "Returned":
            def mark_returned(cid=claim_id, fid=found_id):
                if not messagebox.askyesno(
                    "Confirm Handover",
                    "Confirm that the item has physically been handed to the verified candidate?",
                    parent=win
                ):
                    return
                if not mark_found_item_returned(fid):
                    messagebox.showerror("Update Failed", "Found item record could not be updated.", parent=win)
                    return
                update_claim(cid, "Approved", str(claim.get("Admin Remarks", "")), "Returned")
                messagebox.showinfo("Completed", "Item marked as Returned.", parent=win)
                refresh()

            tk.Button(card, text="Mark Item as Returned", command=mark_returned,
                      bg=GREEN, fg="white").pack(anchor="w", padx=12, pady=8)

    tk.Button(win, text="Close", command=win.destroy, bg=NAVY,
              fg="white", width=15).pack(pady=10)
