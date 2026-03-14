"""
UC-0A — Complaint Classifier
Starter file. Build this using the RICE → agents.md → skills.md → CRAFT workflow.
"""
import argparse
import csv
import re

def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row.
    Returns: dict with keys: complaint_id, category, priority, reason, flag
    """
    desc = row.get("description", "").lower()
    
    # Defaults
    category = "Other"
    priority = "Standard"
    reason = "No clear category matched."
    flag = ""
    
    # Reason tracking
    matched_words = []

    # Priority Check
    urgent_keywords = ["injury", "child", "school", "hospital", "ambulance", "fire", "hazard", "fell", "collapse"]
    found_urgent = [kw for kw in urgent_keywords if kw in desc]
    if found_urgent:
        priority = "Urgent"
        matched_words.extend(found_urgent)
    elif "risk" in desc or "concern" in desc or "danger" in desc:
        priority = "Standard" # Default is Standard, could make Low if no risks, but standard is fine
    else:
        priority = "Low"

    # Category Match
    if "pothole" in desc:
        category = "Pothole"
        matched_words.append("pothole")
    elif "drain block" in desc or "drain blocked" in desc or "blocked drain" in desc:
        category = "Drain Blockage"
        matched_words.append("drain")
    elif "flood" in desc or "waterlogging" in desc:
        category = "Flooding"
        matched_words.append("flood")
    elif "light" in desc or "dark" in desc:
        category = "Streetlight"
        matched_words.append("light")
    elif "waste" in desc or "garbage" in desc or "dead animal" in desc:
        category = "Waste"
        matched_words.append("waste/garbage")
    elif "noise" in desc or "music" in desc or "loud" in desc:
        category = "Noise"
        matched_words.append("noise/music")
    elif "heritage" in desc:
        category = "Heritage Damage"
        matched_words.append("heritage")
    elif "heat" in desc:
        category = "Heat Hazard"
        matched_words.append("heat")
    elif "road" in desc or "crack" in desc or "manhole" in desc or "footpath" in desc:
        category = "Road Damage"
        matched_words.append("road/crack/footpath")
    else:
        category = "Other"
        flag = "NEEDS_REVIEW"
        matched_words.append("ambiguous")
        
    if matched_words:
        reason = f"Description contains: {', '.join(set(matched_words))}."
    else:
        reason = "No distinctive keywords found; falling back to Other."
        
    return {
        "complaint_id": row.get("complaint_id", "UNKNOWN"),
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag
    }


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    """
    results = []
    
    try:
        with open(input_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    res = classify_complaint(row)
                    results.append(res)
                except Exception as e:
                    # Flag nulls securely, not crash on bad rows
                    results.append({
                        "complaint_id": row.get("complaint_id", "ERROR"),
                        "category": "Other",
                        "priority": "Low",
                        "reason": f"Error during classification: {str(e)}",
                        "flag": "NEEDS_REVIEW"
                    })
    except Exception as e:
        print(f"Error reading input file: {e}")
        return

    # Write output
    try:
        with open(output_path, mode='w', encoding='utf-8', newline='') as f:
            fieldnames = ["complaint_id", "category", "priority", "reason", "flag"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in results:
                writer.writerow(row)
    except Exception as e:
        print(f"Error writing output file: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
