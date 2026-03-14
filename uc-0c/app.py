"""
UC-0C app.py — Starter file.
Build this using the RICE + agents.md + skills.md + CRAFT workflow.
See README.md for run command and expected behaviour.
"""
import argparse
import csv
import sys

def load_dataset(input_path: str):
    """
    Reads the raw CSV ward budget dataset, validates its columns, 
    and identifies all null actual_spend rows upfront.
    """
    data_rows = []
    null_report = []

    try:
        with open(input_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            # Simple validation
            required_cols = {'period', 'ward', 'category', 'budgeted_amount', 'actual_spend', 'notes'}
            fieldnames = reader.fieldnames if reader.fieldnames else []
            if not required_cols.issubset(set(fieldnames)):
                print(f"Error: CSV is missing required columns. Requires: {required_cols}")
                sys.exit(1)

            for i, row in enumerate(reader, start=2): # 1 is header
                # Identify null rows (blank or empty string in actual_spend)
                actual = row.get("actual_spend", "").strip()
                if not actual or actual.lower() == 'null':
                    null_report.append({
                        "row": i,
                        "period": row.get("period"),
                        "ward": row.get("ward"),
                        "category": row.get("category"),
                        "notes": row.get("notes", "No reason provided")
                    })
                
                data_rows.append(row)
                
    except Exception as e:
        print(f"Error reading dataset: {e}")
        sys.exit(1)

    # Print Null Report as transparent gatekeeping
    if null_report:
        print(f"\n[DATA QUALITY ALERT] Found {len(null_report)} rows with missing 'actual_spend':")
        for nr in null_report:
             print(f"  - Ward: {nr['ward']} | Category: {nr['category']} | Period: {nr['period']} | Reason: {nr['notes']}")
    else:
        print("\n[DATA QUALITY] No null 'actual_spend' values found.")

    return data_rows


def compute_growth(data: list, ward: str, category: str, growth_type: str) -> list:
    """
    Takes a filtered subset of data for a specific ward and category 
    and computes period-over-period growth safely.
    """
    # Enforcement 1: Never aggregate across wards or categories unless instructed (we refuse here).
    if not ward or not category:
        print("\n[ERROR] Refusing calculation: Aggregation across multiple wards or categories is strictly forbidden without explicit instruction.")
        print("You must specify both --ward and --category.")
        sys.exit(1)

    # Filter data to the specific ward and category
    filtered = [r for r in data if r.get('ward') == ward and r.get('category') == category]
    
    if not filtered:
        print(f"\n[ERROR] No data found for Ward: '{ward}' and Category: '{category}'")
        sys.exit(1)

    # Sort chronologically (assuming period is YYYY-MM)
    filtered.sort(key=lambda x: x.get('period'))

    results = []
    
    # Calculate Growth
    for i in range(len(filtered)):
        current_row = filtered[i]
        period = current_row.get('period')
        notes = current_row.get('notes', '').strip()
        
        # Current Value
        curr_spend_str = current_row.get('actual_spend', '').strip()
        
        row_result = {
            "period": period,
            "ward": ward,
            "category": category,
            "actual_spend": curr_spend_str if curr_spend_str else "NULL",
            "growth_percent": "",
            "formula_used": "",
            "flag": ""
        }

        # Enforcement 2: Flag Nulls safely
        if not curr_spend_str:
             row_result["flag"] = f"Must be flagged — {notes}"
             row_result["growth_percent"] = "n/a"
             row_result["formula_used"] = "n/a (Missing data)"
             results.append(row_result)
             continue

        # Get numeric value
        try:
             curr_spend = float(curr_spend_str)
        except ValueError:
             row_result["flag"] = "Error: Invalid number format"
             results.append(row_result)
             continue

        # Mathematical Calculation (MoM)
        if growth_type.lower() == "mom":
            if i == 0:
                 row_result["growth_percent"] = "n/a"
                 row_result["formula_used"] = "Base month (no previous data)"
            else:
                 prev_row = filtered[i-1]
                 prev_spend_str = prev_row.get('actual_spend', '').strip()
                 
                 if not prev_spend_str:
                      row_result["flag"] = "Previous month data missing — cannot compute MoM"
                      row_result["growth_percent"] = "n/a"
                      row_result["formula_used"] = "n/a"
                 else:
                      try:
                          prev_spend = float(prev_spend_str)
                          if prev_spend == 0:
                              row_result["growth_percent"] = "n/a (Div by Zero)"
                              row_result["formula_used"] = f"(({curr_spend} - 0) / 0) * 100"
                          else:
                              growth = ((curr_spend - prev_spend) / prev_spend) * 100
                              
                              # Enforcement 3: Show exact formula alongside result
                              sign = "+" if growth > 0 else ""
                              row_result["growth_percent"] = f"{sign}{growth:.1f}%"
                              row_result["formula_used"] = f"(({curr_spend} - {prev_spend}) / {prev_spend}) * 100 [MoM]"
                      except ValueError:
                          row_result["flag"] = "Previous month data invalid number"
                          
        else:
             print(f"\n[ERROR] Unrecognized growth type: {growth_type}")
             sys.exit(1)
             
        results.append(row_result)

    return results


def write_output(results: list, output_path: str):
    fieldnames = ["period", "ward", "category", "actual_spend", "growth_percent", "formula_used", "flag"]
    try:
        with open(output_path, mode='w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in results:
                writer.writerow(row)
        print(f"\nSuccess. Wrote {len(results)} computed records to {output_path}")
    except Exception as e:
        print(f"Error writing output file: {e}")


def main():
    parser = argparse.ArgumentParser(description="UC-0C Growth Calculator")
    parser.add_argument("--input", required=True, help="Path to input budget CSV")
    parser.add_argument("--output", required=True, help="Path to output computed CSV")
    
    # Enforcement 4: If growth type not specified, ask.
    parser.add_argument("--growth-type", required=False, help="Must explicitly specify MoM, YoY, etc.", default=None)
    parser.add_argument("--ward", required=False, help="Target ward for isolation", default=None)
    parser.add_argument("--category", required=False, help="Target category for isolation", default=None)
    args = parser.parse_args()

    if not args.growth_type:
        print("[ERROR] Refusal: --growth-type was not explicitly specified (e.g., 'MoM'). I am forbidden from guessing the formula.")
        sys.exit(1)

    print(f"\n[INIT] Loading dataset: {args.input}")
    data_rows = load_dataset(args.input)
    
    print(f"[COMPUTE] Calculating {args.growth_type} growth for '{args.ward}' / '{args.category}'...")
    results = compute_growth(data_rows, args.ward, args.category, args.growth_type)
    
    write_output(results, args.output)


if __name__ == "__main__":
    main()
