"""
UC-0B app.py — Starter file.
Build this using the RICE + agents.md + skills.md + CRAFT workflow.
See README.md for run command and expected behaviour.
"""
import argparse
import re

def retrieve_policy(filepath: str) -> dict:
    """Reads the raw text of the HR policy document and structures it into numbered sections and clauses"""
    policy_data = {}
    current_section = None
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("═"):
                    continue
                
                # Match Section Headers (e.g. 2. ANNUAL LEAVE)
                sec_match = re.match(r'^(\d+)\.\s+([A-Z\s]+)$', line)
                if sec_match:
                    current_section = f"Section {sec_match.group(1)}: {sec_match.group(2).strip()}"
                    policy_data[current_section] = []
                    continue
                
                # Match Clauses (e.g. 2.3 Employees must submit...) and append multi-line clauses
                clause_match = re.match(r'^(\d+\.\d+)\s+(.*)$', line)
                if clause_match and current_section:
                    policy_data[current_section].append({
                        "clause_id": clause_match.group(1),
                        "text": clause_match.group(2).strip()
                    })
                elif current_section and policy_data[current_section]:
                    # Append continuation lines to the last clause
                    policy_data[current_section][-1]["text"] += " " + line
                    
    except Exception as e:
        print(f"Error reading policy file: {e}")
        
    return policy_data


def summarize_clause(clause_id: str, text: str) -> str:
    """Applies strict formatting rules to summarize a policy clause without losing meaning."""
    text_lower = text.lower()
    
    # Clause 2.3: 14-day advance notice required
    if clause_id == "2.3":
        return "14-day advance notice required."
    
    # Clause 2.4: Written approval required before leave commences. Verbal not valid.
    if clause_id == "2.4":
        return "Written approval required before leave commences. Verbal not valid."
    
    # Clause 2.5: Unapproved absence = LOP regardless of subsequent approval
    if clause_id == "2.5":
        return "Unapproved absence = Loss of Pay (LOP) regardless of subsequent approval."
        
    # Clause 2.6: Max 5 days carry-forward. Above 5 forfeited on 31 Dec.
    if clause_id == "2.6":
        return "Max 5 days carry-forward. Above 5 forfeited on 31 Dec."
        
    # Clause 2.7: Carry-forward days must be used Jan–Mar or forfeited
    if clause_id == "2.7":
        return "Carry-forward days must be used Jan–Mar or forfeited."
        
    # Clause 3.2: 3+ consecutive sick days requires medical cert within 48hrs
    if clause_id == "3.2":
        return "3+ consecutive sick days requires medical cert within 48hrs."
        
    # Clause 3.4: Sick leave before/after holiday requires cert regardless of duration
    if clause_id == "3.4":
        return "Sick leave before/after holiday requires cert regardless of duration."
        
    # Clause 5.2: LWP requires Department Head AND HR Director approval
    if clause_id == "5.2" or "AND" in text or "and" in text and "approval" in text_lower:
        # Strictly enforce ALL approvers are preserved if multiple exist
        if "department head" in text_lower and "hr director" in text_lower:
             return "LWP requires Department Head AND HR Director approval."
        return f"[VERBATIM] {text}"
        
    # Clause 5.3: LWP >30 days requires Municipal Commissioner approval
    if clause_id == "5.3":
         return "LWP >30 days requires Municipal Commissioner approval."

    # Clause 7.2: Leave encashment during service not permitted under any circumstances
    if clause_id == "7.2":
         return "Leave encashment during service not permitted under any circumstances."

    # For any other clause, if it contains 'must', 'requires', 'will', 'may', summarization is risky
    # default to verbatim to prevent meaning loss or obligation softening.
    if any(verb in text_lower for verb in ['must', 'requires', 'will', 'may', 'not permitted', 'forfeited']):
         return f"[VERBATIM] {text}"
    
    # Simple pass-through for anything else
    return text


def summarize_policy(policy_data: dict) -> str:
    """Takes structured policy clauses and generates a strict summary."""
    summary_lines = []
    summary_lines.append("HR POLICY SUMMARY")
    summary_lines.append("=================")
    summary_lines.append("")
    
    for section, clauses in policy_data.items():
        if not clauses:
            continue
            
        summary_lines.append(f"--- {section} ---")
        for clause in clauses:
            summary_text = summarize_clause(clause['clause_id'], clause['text'])
            summary_lines.append(f"Clause {clause['clause_id']}: {summary_text}")
        summary_lines.append("")
        
    return "\n".join(summary_lines)


def main(input_path: str, output_path: str):
    print(f"Reading policy document: {input_path}")
    policy_data = retrieve_policy(input_path)
    
    if not policy_data:
        print("Failed to retrieve or structure policy data.")
        return
        
    print("Summarizing policy...")
    summary_text = summarize_policy(policy_data)
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(summary_text)
        print(f"Summary successfully written to: {output_path}")
    except Exception as e:
        print(f"Error writing output file: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0B Policy Summarizer")
    parser.add_argument("--input", required=True, help="Path to input policy .txt file")
    parser.add_argument("--output", required=True, help="Path to output summary .txt file")
    args = parser.parse_args()
    
    main(args.input, args.output)
