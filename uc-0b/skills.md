skills:
  - name: retrieve_policy
    description: Reads the raw text of the HR policy document and structures it into numbered sections and clauses for accurate processing.
    input: The file path string pointing to the policy `.txt` file.
    output: A structured dictionary or text block containing the sections and their respective numbered clauses.
    error_handling: Refuse to process and return an error if the file cannot be read, is empty, or does not follow a numbered clause structure.

  - name: summarize_policy
    description: Takes the structured policy clauses and generates a strict, highly accurate summary preserving all requirements and multi-conditions.
    input: The structured clauses extracted by the retrieve_policy skill.
    output: A single string containing the summarized policy, ensuring NO critical conditions or multi-approvers are dropped.
    error_handling: If a clause's meaning becomes ambiguous when summarized, output the clause exactly as written in the source and prefix it with "[VERBATIM]".
