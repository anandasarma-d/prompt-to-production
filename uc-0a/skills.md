skills:
  - name: classify_complaint
    description: Analyzes a single citizen complaint to determine its category, priority, and assigns a reason and review flag.
    input: A dictionary representing a single row of a CSV, containing the complaint fields.
    output: A dictionary containing exact keys - complaint_id, category, priority, reason, flag.
    error_handling: If the input is fundamentally malformed or missing a description, return category Other, priority Low, and set flag NEEDS_REVIEW.

  - name: batch_classify
    description: Reads an input CSV of complaints, applies classify_complaint to each row, and writes the results to an output CSV.
    input: The file path string to the input CSV and the file path string for the output CSV.
    output: A newly created CSV file at the specified output path containing the classified results.
    error_handling: Must flag nulls securely, not crash on bad rows, and ensure the output CSV is generated for all successfully processed rows, logging or skipping rows that fail completely.
