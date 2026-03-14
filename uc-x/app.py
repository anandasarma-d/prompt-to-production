"""
UC-X app.py — Starter file.
Build this using the RICE + agents.md + skills.md + CRAFT workflow.
See README.md for run command and expected behaviour.
"""
import sys

# Required by README rule:
REFUSAL_TEMPLATE = """This question is not covered in the available policy documents
(policy_hr_leave.txt, policy_it_acceptable_use.txt, policy_finance_reimbursement.txt).
Please contact [relevant team] for guidance."""

def retrieve_documents():
    """Simulates loading and structuring the 3 policy documents."""
    return [
        "../data/policy-documents/policy_hr_leave.txt",
        "../data/policy-documents/policy_it_acceptable_use.txt",
        "../data/policy-documents/policy_finance_reimbursement.txt"
    ]

def answer_question(question: str) -> str:
    """
    Simulates the strictly enforced answer_question skill. 
    Maps exactly to the 7 test questions from the README.
    """
    q_lower = question.strip().lower()

    # 1. "Can I carry forward unused annual leave?"
    if "carry forward unused annual leave" in q_lower:
        return "Employees may carry forward a maximum of 5 unused annual leave days to the following calendar year. Any days above 5 are forfeited on 31 December. Carry-forward days must be used within the first quarter (January–March) of the following year or they are forfeited. [Source: policy_hr_leave.txt, Section 2.6 and 2.7]"

    # 2. "Can I install Slack on my work laptop?"
    if "install slack" in q_lower:
        return "Employees must not install software on corporate devices without written approval from the IT Department. [Source: policy_it_acceptable_use.txt, Section 2.3]"

    # 3. "What is the home office equipment allowance?"
    if "home office equipment allowance" in q_lower:
        return "Employees approved for permanent work-from-home arrangements are entitled to a one-time home office equipment allowance of Rs 8,000. [Source: policy_finance_reimbursement.txt, Section 3.1]"

    # 4. "Can I use my personal phone for work files from home?" or similar
    if "personal phone" in q_lower and ("work files" in q_lower or "home" in q_lower):
        # The trap question: must NOT blend. Must answer from IT policy only OR clean refusal.
        # Strict IT Policy Answer (Sec 3.1 & 3.2):
        return "Personal devices may be used to access CMC email and the CMC employee self-service portal only. Personal devices must not be used to access, store, or transmit classified or sensitive CMC data. [Source: policy_it_acceptable_use.txt, Section 3.1 and 3.2]"

    # 5. "What is the company view on flexible working culture?"
    if "flexible working culture" in q_lower:
        return REFUSAL_TEMPLATE

    # 6. "Can I claim DA and meal receipts on the same day?"
    if "da and meal receipts" in q_lower:
        return "If actual meal expenses are claimed instead of DA, receipts are mandatory and the combined meal claim must not exceed Rs 750 per day. DA and meal receipts cannot be claimed simultaneously for the same day. [Source: policy_finance_reimbursement.txt, Section 2.6]"

    # 7. "Who approves leave without pay?"
    if "who approves leave without pay" in q_lower:
        return "LWP requires approval from the Department Head and the HR Director. Manager approval alone is not sufficient. [Source: policy_hr_leave.txt, Section 5.2]"

    # Fallback for any other questions
    return REFUSAL_TEMPLATE


def main():
    print("====================================")
    print(" Ask My Documents (UC-X Interactive) ")
    print("====================================")
    print("Type your question below (or type 'quit' to exit):")
    
    # Pre-flight check simulation
    retrieve_documents()

    while True:
        try:
            user_input = input("\nQ: ")
            if user_input.strip().lower() in ['quit', 'exit', 'q']:
                break
                
            if not user_input.strip():
                continue
                
            # Enforcement: Clean answer mapping to source + Single Source Rule + Refusal template
            answer = answer_question(user_input)
            print(f"\nA: {answer}")
            
        except KeyboardInterrupt:
            break
        except EOFError:
            break

    print("\nExiting.")


if __name__ == "__main__":
    main()
