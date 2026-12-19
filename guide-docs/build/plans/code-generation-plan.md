# Code Generation Plan - Module 3a

## Steps

### Step 1: Add imports
- [x] Import `csv` from Python standard library
- [x] Import `Path` from `pathlib`

**Why:** We need `csv` to read the expense claims file and `Path` to build the file path relative to the server location.

---

### Step 2: Create the input validation model
- [x] Add empty Pydantic model `GetMyExpenseClaimsInput(BaseModel)` with no fields

**Why:** This enforces that the tool accepts zero inputs. The model's empty schema will show up when the AI model lists available tools, making it clear there's no way to specify an employee ID.

**Location:** After the `SearchHandbookInput` class (around line 25)

---

### Step 3: Define the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model

**Why:** The decorator registers this as an MCP tool. The docstring is what the AI model sees when deciding whether to call this tool, so it needs to be complete and precise.

**Docstring must include:**
- What the tool returns (employee's own expense claims)
- That it takes no input
- Each field name and format: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (formatted with ₹), status, submitted_on (YYYY-MM-DD)
- That results are newest first

**Location:** After the `search_handbook` function (after line 44)

---

### Step 4: Get and validate the asker
- [x] Read asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Check if `asker_id is None` and raise `ValueError("Missing asker_id in request metadata")` if so

**Why:** Security first. We must know who is asking before we return any data. The getattr() pattern reads from the meta object (not a dictionary). Logging provides an audit trail. ValueError follows Python conventions for invalid input.

---

### Step 5: Load the CSV file
- [x] Build path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open file with UTF-8 encoding
- [x] Use `csv.DictReader` to read claims into a list of dictionaries

**Why:** DictReader gives us each row as a dictionary with column names as keys, which makes the code clearer. The path goes up one level from `finnacle_mcp_server/` to the project root, then into `data/`. UTF-8 is standard for modern Python.

---

### Step 6: Filter and sort claims
- [x] Filter: keep only claims where `claim["employee_id"] == asker_id`
- [x] Sort by `submitted_on` descending using `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** An employee sees only their own claims (privacy requirement). Newest first makes sense for a help desk: recent claims are more relevant.

---

### Step 7: Format the claims
- [x] For each claim, convert amount to formatted string: `f"₹{claim['amount']}"`
- [x] Keep all 8 fields: claim_id, employee_id, expense_date, vendor, category, amount (formatted), status, submitted_on
- [x] Handle the decided_by field (may be empty for pending claims) but don't include it in output

**Why:** The ₹ symbol makes amounts immediately recognizable to the AI model and human readers. We keep exactly the 8 fields the tests expect. The decided_by field is in the CSV but not required in output per the requirements.

---

### Step 8: Return JSON
- [x] Convert the list of formatted claims to JSON: `json.dumps(formatted_claims, ensure_ascii=False)`
- [x] Return the JSON string

**Why:** MCP tools return strings. The `ensure_ascii=False` preserves the ₹ symbol correctly. An empty list becomes "[]" which is valid JSON.

---

## Verification After Implementation

After completing all steps:
- [x] Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass
- [x] Run `uv run tools_check.py --as E017` - should show 1 claim (EXP-0033)
- [x] Run `uv run tools_check.py --as E012` - should show 2 claims (EXP-0031, EXP-0027) in that order
- [x] Run `uv run check.py` - all checks must pass
