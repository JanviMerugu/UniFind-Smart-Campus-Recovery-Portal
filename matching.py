import os
import re
import hashlib
from difflib import SequenceMatcher
from datetime import datetime

import torch
import torch.nn.functional as F
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

from storage import (
    load_lost_items, load_found_items, load_matches,
    save_or_update_match, update_notification_status
)
from notifications import send_match_email

MODEL_NAME = "openai/clip-vit-base-patch32"
_model = None
_processor = None


def _load_clip():
    global _model, _processor
    if _model is None or _processor is None:
        print("Loading CLIP model...")
        _processor = CLIPProcessor.from_pretrained(MODEL_NAME)
        _model = CLIPModel.from_pretrained(MODEL_NAME)
        _model.eval()
        print("CLIP model loaded successfully!")
    return _model, _processor


def get_image_features(image_path):
    if not image_path or not os.path.isfile(image_path):
        return None
    try:
        model, processor = _load_clip()
        image = Image.open(image_path).convert("RGB")
        inputs = processor(images=image, return_tensors="pt")
        with torch.no_grad():
            output = model.vision_model(pixel_values=inputs["pixel_values"])
            features = model.visual_projection(output.pooler_output)
            features = F.normalize(features, p=2, dim=-1)
        return features
    except Exception as error:
        print("Image processing error:", error)
        return None


def compare_images(lost_image, found_image):
    lost_features = get_image_features(lost_image)
    found_features = get_image_features(found_image)
    if lost_features is None or found_features is None:
        return None
    cosine = torch.sum(lost_features * found_features).item()
    return round(max(0.0, min(100.0, cosine * 100.0)), 2)


def _text_similarity(first, second):
    first = re.sub(r"\s+", " ", str(first or "").lower()).strip()
    second = re.sub(r"\s+", " ", str(second or "").lower()).strip()
    if not first or not second:
        return 0.0
    return round(SequenceMatcher(None, first, second).ratio() * 100, 2)


def _match_id(lost, found):
    # Older Excel rows may not have Record IDs, so use stable item details as fallback.
    lost_key = lost.get("record_id") or "|".join(
        str(lost.get(key, "")) for key in ("name", "date", "contact", "image")
    )
    found_key = found.get("record_id") or "|".join(
        str(found.get(key, "")) for key in ("name", "date", "contact", "image")
    )
    raw = f"{lost_key}|{found_key}"
    return "M-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12].upper()


def calculate_match(lost, found):
    image_score = compare_images(lost.get("image", ""), found.get("image", ""))
    if image_score is None:
        return None

    name_score = _text_similarity(lost.get("name"), found.get("name"))
    category_score = _text_similarity(lost.get("category"), found.get("category"))
    description_score = _text_similarity(lost.get("description"), found.get("description"))
    location_score = _text_similarity(lost.get("location"), found.get("location"))

    overall = (
        image_score * 0.60
        + name_score * 0.10
        + category_score * 0.10
        + description_score * 0.10
        + location_score * 0.10
    )

    return {
        "image": image_score,
        "name": name_score,
        "category": category_score,
        "description": description_score,
        "location": location_score,
        "overall": round(overall, 2)
    }


def find_matching_items(lost_items, found_items, threshold=70):
    matches = []
    for lost in lost_items:
        for found in found_items:
            scores = calculate_match(lost, found)
            if scores is None or scores["overall"] < threshold:
                continue
            matches.append({
                "match_id": _match_id(lost, found),
                "lost_record_id": lost.get("record_id", ""),
                "found_record_id": found.get("record_id", ""),
                "lost_item": lost.get("name", ""),
                "found_item": found.get("name", ""),
                "lost_contact": lost.get("contact", ""),
                "lost_email": lost.get("email", ""),
                "found_contact": found.get("contact", ""),
                "name_similarity": scores["name"],
                "category_similarity": scores["category"],
                "description_similarity": scores["description"],
                "location_similarity": scores["location"],
                "image_similarity": scores["image"],
                "overall_similarity": scores["overall"],
                "lost_image": lost.get("image", ""),
                "found_image": found.get("image", ""),
                "match_date": datetime.now().strftime("%d-%m-%Y %H:%M"),
                "lost_record": lost,
                "found_record": found
            })
    matches.sort(key=lambda m: m["overall_similarity"], reverse=True)
    return matches


def process_all_matches():
    """Compare all records, save matches, and email the lost reporter once."""
    lost_items = load_lost_items()
    found_items = load_found_items()
    matches = find_matching_items(lost_items, found_items)
    previous = {str(m.get("Match ID")): m for m in load_matches()}

    for match in matches:
        match_id = match["match_id"]
        old = previous.get(match_id, {})
        notification_status = str(old.get("Notification Status") or "Pending")

        excel_record = {
            "Match ID": match_id,
            "Lost Record ID": match["lost_record_id"],
            "Found Record ID": match["found_record_id"],
            "Lost Item": match["lost_item"],
            "Found Item": match["found_item"],
            "Lost Contact": match["lost_contact"],
            "Lost Email": match["lost_email"],
            "Found Contact": match["found_contact"],
            "Name Similarity": match["name_similarity"],
            "Category Similarity": match["category_similarity"],
            "Description Similarity": match["description_similarity"],
            "Location Similarity": match["location_similarity"],
            "Image Similarity": match["image_similarity"],
            "Overall Similarity": match["overall_similarity"],
            "Lost Image": match["lost_image"],
            "Found Image": match["found_image"],
            "Match Date": old.get("Match Date") or match["match_date"],
            "Notification Status": notification_status,
            "Verification Status": old.get("Verification Status") or "Pending"
        }
        save_or_update_match(excel_record)

        if notification_status != "Sent":
            success, info = send_match_email(
                match["lost_record"], match["found_record"],
                match["overall_similarity"], match_id
            )
            status = "Sent" if success else (
                "Not Configured" if "not configured" in info.lower()
                or "missing" in info.lower() else "Failed"
            )
            update_notification_status(match_id, status)
            if not success:
                print(f"Email for {match_id}: {info}")

    return matches
