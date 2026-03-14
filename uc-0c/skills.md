skills:
  - name: load_dataset
    description: Reads the raw CSV ward budget dataset, validates its columns, and identifies all null rows upfront.
    input: The file path string pointing to the budget `.csv` file.
    output: A structured dictionary of the dataset alongside a summary report of the total null count and their specific row locations.
    error_handling: Refuse to process and return an error if the specific ward or category does not exist in the dataset, or if critical columns are completely missing.

  - name: compute_growth
    description: Takes a filtered subset of data for a specific ward and category and computes period-over-period growth.
    input: A list of dicts representing chronological data rows for a single ward/category, along with the specified growth type string.
    output: A formatted report table containing the calculated growth and the transparent mathematical formula used.
    error_handling: If a specific row's 'actual_spend' is null or missing, skip the calculation, format the row to explicitly state "Must be flagged - [reason from notes]", and continue to the next computation.
