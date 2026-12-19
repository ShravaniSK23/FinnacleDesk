# Requirements Verification Questions - Module 3a

Please answer each question by choosing an option or writing your own under "Other". I'll use these answers to write the requirements.

---

## Question 1: Error handling for missing asker_id
When `asker_id` is `None` (missing from the request metadata), what should the tool do?

**Options:**
- A. Raise a `ValueError` with message "Missing asker_id in request metadata"
- B. Raise a `RuntimeError` with message "No asker provided"
- C. Return an empty list (no claims)
- D. Other (please describe)

**Recommended:** A — `ValueError` is the Python convention for invalid input, and the message is explicit about what's missing.

[Answer]: A

---

## Question 2: Unknown employee ID
When an employee ID exists in the metadata but is not in `employees.csv` (for example "E999"), what should the tool return?

**Options:**
- A. Return an empty list (the employee exists but has no claims yet)
- B. Raise an error "Unknown employee"
- C. Log a warning and return empty list
- D. Other (please describe)

**Recommended:** A — The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is practical: a new employee has no claims yet.

[Answer]: A

---

## Question 3: CSV file location
The claims data is in `data/expense_claims.csv`. Should the tool:

**Options:**
- A. Use a relative path from the server file: `../data/expense_claims.csv`
- B. Use an absolute path built from the project root (similar to how the handbook index uses a path)
- C. Load it once at server startup and cache it in memory
- D. Other (please describe)

**Recommended:** A — Simple and matches the project structure. The server runs from the project root (see `mcp_runtime.py` line `cwd=str(PROJECT_FOLDER)`), so relative paths work.

[Answer]: A

---

## Question 4: Amount field format
The CSV has amounts like `650`, `4200`. Should the JSON return them as:

**Options:**
- A. Numbers (integers): `"amount": 650`
- B. Strings: `"amount": "650"`
- C. Formatted with rupee symbol: `"amount": "₹650"`
- D. Other (please describe)

**Recommended:** A — Numbers are easier for the AI model to compare and calculate. The tool description will say "amounts in rupees" so the model knows the currency.

[Answer]: C

---

## Question 5: Logging detail
When the tool is called, what should be logged to stderr?

**Options:**
- A. Just "get_my_expense_claims called by E012"
- B. "get_my_expense_claims called by E012, returned 2 claims"
- C. No logging (the tool is simple enough)
- D. Other (please describe)

**Recommended:** A — Matches the pattern of `search_handbook`. Shows who called it for audit purposes, without cluttering logs with result counts.

[Answer]: A

---

## Question 6: Field name consistency
The CSV has `claim_id`, `employee_id`, `expense_date`, etc. Should the JSON output:

**Options:**
- A. Keep the exact CSV column names (snake_case)
- B. Convert to camelCase for JSON convention (`claimId`, `employeeId`)
- C. Shorten or rename fields for the AI model
- D. Other (please describe)

**Recommended:** A — Keep CSV names exactly. This is simpler, and Python/FastAPI projects commonly use snake_case throughout. The test file expects `claim_id`, `employee_id`, etc.

[Answer]: B

---

# Assumptions

1. **CSV structure is stable:** The columns in `expense_claims.csv` won't change during this module.
2. **No pagination needed:** The test data has 6 claims total, with at most 2 per employee. For this module, returning all claims at once is acceptable.
3. **No filtering by status or date:** The tool returns all claims for an employee, regardless of whether they're pending or approved. Part 3b (the agent) might add filtering later if needed.
4. **CSV encoding is UTF-8:** Standard for modern Python projects.
5. **Thread safety not required:** Each MCP call opens a fresh connection with its own process (see `mcp_runtime.py`), so there's no shared state between calls.
