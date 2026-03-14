skills:
  - name: retrieve_documents
    description: Loads all policy text files and rigorously indexes their content mapped to the exact document name and structured section numbers.
    input: A list of file path strings pointing to `policy_hr_leave.txt`, `policy_it_acceptable_use.txt`, and `policy_finance_reimbursement.txt`.
    output: A structured dictionary containing the parsed text, heavily indexed by document origin and section number.
    error_handling: Refuse to process and return an error if a document cannot be accessed or parsed into numbered sections.

  - name: answer_question
    description: Searches the indexed policy documents to construct an answer based strictly on a single document source and explicitly cites it.
    input: The user's question string and the structured dictionary output from the retrieve_documents skill.
    output: A single string containing the strict cited answer, or verbatim the required refusal template.
    error_handling: Return the exact refusal template if the answer is completely missing, ambiguously split across multiple documents, or requires any interpretative hedging to answer.
