import os
import uuid
from openpyxl import Workbook, load_workbook

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOST_FILE = os.path.join(DATA_DIR, "lost_items.xlsx")
FOUND_FILE = os.path.join(DATA_DIR, "found_items.xlsx")
MATCH_FILE = os.path.join(DATA_DIR, "matches.xlsx")

ITEM_HEADERS = [
    "Record ID", "Item Name", "Category", "Description",
    "Location", "Date", "Contact", "Email", "Status", "Image"
]

MATCH_HEADERS = [
    "Match ID", "Lost Record ID", "Found Record ID",
    "Lost Item", "Found Item", "Lost Contact", "Lost Email",
    "Found Contact", "Name Similarity", "Category Similarity",
    "Description Similarity", "Location Similarity",
    "Image Similarity", "Overall Similarity",
    "Lost Image", "Found Image", "Match Date",
    "Notification Status", "Verification Status"
]


def _ensure_workbook(path, headers, sheet_name):
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(path):
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name
        ws.append(headers)
        wb.save(path)
        wb.close()
        return

    # Add new columns to older workbooks without deleting existing records.
    wb = load_workbook(path)
    ws = wb.active
    existing = [cell.value for cell in ws[1]]
    changed = False
    for header in headers:
        if header not in existing:
            ws.cell(row=1, column=len(existing) + 1, value=header)
            existing.append(header)
            changed = True
    if changed:
        wb.save(path)
    wb.close()


def _read_records(path, headers):
    _ensure_workbook(path, headers, "Items")
    wb = load_workbook(path, data_only=True)
    ws = wb.active
    columns = {str(cell.value): index for index, cell in enumerate(ws[1])}
    records = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(value is not None for value in row):
            continue
        record = {}
        for header in headers:
            index = columns.get(header)
            record[header] = row[index] if index is not None and index < len(row) else ""
        records.append(record)
    wb.close()
    return records


def _append_record(path, headers, record):
    _ensure_workbook(path, headers, "Items")
    wb = load_workbook(path)
    ws = wb.active
    columns = {str(cell.value): index + 1 for index, cell in enumerate(ws[1])}
    row_number = ws.max_row + 1
    for header in headers:
        ws.cell(row=row_number, column=columns[header], value=record.get(header, ""))
    wb.save(path)
    wb.close()


def _to_public_item(record):
    return {
        "record_id": str(record.get("Record ID") or ""),
        "name": str(record.get("Item Name") or ""),
        "category": str(record.get("Category") or ""),
        "description": str(record.get("Description") or ""),
        "location": str(record.get("Location") or ""),
        "date": str(record.get("Date") or ""),
        "contact": str(record.get("Contact") or ""),
        "email": str(record.get("Email") or ""),
        "status": str(record.get("Status") or ""),
        "image": str(record.get("Image") or "")
    }


def save_lost_item(item):
    record = {
        "Record ID": item.get("record_id") or uuid.uuid4().hex,
        "Item Name": item.get("name", ""),
        "Category": item.get("category", ""),
        "Description": item.get("description", ""),
        "Location": item.get("location", ""),
        "Date": item.get("date", ""),
        "Contact": item.get("contact", ""),
        "Email": item.get("email", ""),
        "Status": "Lost",
        "Image": item.get("image", "")
    }
    _append_record(LOST_FILE, ITEM_HEADERS, record)
    return record["Record ID"]


def save_found_item(item):
    record = {
        "Record ID": item.get("record_id") or uuid.uuid4().hex,
        "Item Name": item.get("name", ""),
        "Category": item.get("category", ""),
        "Description": item.get("description", ""),
        "Location": item.get("location", ""),
        "Date": item.get("date", ""),
        "Contact": item.get("contact", ""),
        "Email": "",
        "Status": "Found",
        "Image": item.get("image", "")
    }
    _append_record(FOUND_FILE, ITEM_HEADERS, record)
    return record["Record ID"]


def load_lost_items():
    return [_to_public_item(r) for r in _read_records(LOST_FILE, ITEM_HEADERS)]


def load_found_items():
    return [_to_public_item(r) for r in _read_records(FOUND_FILE, ITEM_HEADERS)]


def load_matches():
    _ensure_workbook(MATCH_FILE, MATCH_HEADERS, "Matches")
    wb = load_workbook(MATCH_FILE, data_only=True)
    ws = wb.active
    columns = {str(cell.value): index for index, cell in enumerate(ws[1])}
    records = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(v is not None for v in row):
            continue
        records.append({
            header: (row[columns[header]] if columns[header] < len(row) else "")
            for header in MATCH_HEADERS
        })
    wb.close()
    return records


def save_or_update_match(match):
    _ensure_workbook(MATCH_FILE, MATCH_HEADERS, "Matches")
    wb = load_workbook(MATCH_FILE)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    id_col = headers.index("Match ID") + 1
    target_row = None
    for row in range(2, ws.max_row + 1):
        if ws.cell(row, id_col).value == match.get("Match ID"):
            target_row = row
            break
    if target_row is None:
        target_row = ws.max_row + 1
    for header in MATCH_HEADERS:
        col = headers.index(header) + 1
        # Preserve a previously sent status when refreshing a match.
        if header == "Notification Status" and ws.cell(target_row, col).value == "Sent":
            match[header] = "Sent"
        ws.cell(target_row, col, match.get(header, ""))
    wb.save(MATCH_FILE)
    wb.close()


def update_notification_status(match_id, status):
    _ensure_workbook(MATCH_FILE, MATCH_HEADERS, "Matches")
    wb = load_workbook(MATCH_FILE)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    id_col = headers.index("Match ID") + 1
    status_col = headers.index("Notification Status") + 1
    for row in range(2, ws.max_row + 1):
        if ws.cell(row, id_col).value == match_id:
            ws.cell(row, status_col, status)
            break
    wb.save(MATCH_FILE)
    wb.close()


# ---------------- CLAIM AND ITEM RECOVERY STORAGE ----------------

CLAIM_FILE = os.path.join(DATA_DIR, "claims.xlsx")
CLAIM_HEADERS = [
    "Claim ID", "Match ID", "Lost Record ID", "Found Record ID",
    "Candidate Name", "Candidate Contact", "Candidate Email",
    "Ownership Proof", "Claim Date", "Admin Decision",
    "Admin Remarks", "Return Status", "Decision Date"
]


def load_claims():
    rows = _read_records(CLAIM_FILE, CLAIM_HEADERS)
    return rows


def save_claim(claim):
    import datetime
    record = {
        "Claim ID": claim.get("Claim ID") or ("C-" + uuid.uuid4().hex[:10].upper()),
        "Match ID": claim.get("Match ID", ""),
        "Lost Record ID": claim.get("Lost Record ID", ""),
        "Found Record ID": claim.get("Found Record ID", ""),
        "Candidate Name": claim.get("Candidate Name", ""),
        "Candidate Contact": claim.get("Candidate Contact", ""),
        "Candidate Email": claim.get("Candidate Email", ""),
        "Ownership Proof": claim.get("Ownership Proof", ""),
        "Claim Date": claim.get("Claim Date") or datetime.datetime.now().strftime("%d-%m-%Y %H:%M"),
        "Admin Decision": "Pending",
        "Admin Remarks": "",
        "Return Status": "Not Returned",
        "Decision Date": ""
    }
    _append_record(CLAIM_FILE, CLAIM_HEADERS, record)
    return record["Claim ID"]


def update_claim(claim_id, decision, remarks="", return_status=None):
    import datetime
    _ensure_workbook(CLAIM_FILE, CLAIM_HEADERS, "Claims")
    wb = load_workbook(CLAIM_FILE)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    id_col = headers.index("Claim ID") + 1
    for row in range(2, ws.max_row + 1):
        if str(ws.cell(row, id_col).value) == str(claim_id):
            ws.cell(row, headers.index("Admin Decision") + 1, decision)
            ws.cell(row, headers.index("Admin Remarks") + 1, remarks)
            ws.cell(row, headers.index("Decision Date") + 1,
                    datetime.datetime.now().strftime("%d-%m-%Y %H:%M"))
            if return_status is not None:
                ws.cell(row, headers.index("Return Status") + 1, return_status)
            wb.save(CLAIM_FILE)
            wb.close()
            return True
    wb.close()
    return False


def mark_found_item_returned(found_record_id):
    """Update the matching found-item row to Returned."""
    _ensure_workbook(FOUND_FILE, ITEM_HEADERS, "Items")
    wb = load_workbook(FOUND_FILE)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    id_col = headers.index("Record ID") + 1
    status_col = headers.index("Status") + 1
    for row in range(2, ws.max_row + 1):
        if str(ws.cell(row, id_col).value) == str(found_record_id):
            ws.cell(row, status_col, "Returned")
            wb.save(FOUND_FILE)
            wb.close()
            return True
    wb.close()
    return False
