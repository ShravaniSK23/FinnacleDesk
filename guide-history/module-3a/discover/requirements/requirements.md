# Requirements - Module 3a: Employee Expense Claims Tool

## Goal
Add a secure MCP tool that returns an employee's own expense claims. The tool enforces data privacy by reading who is asking from the system context, never from arguments the AI model controls.

## Functional Requirements

### FR1: Tool Declaration
The tool `get_my_expense_claims` is declared in `finnacle_mcp_server/server.py` using FastMCP's `@mcp.tool()` decorator.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

### FR2: Zero-Input Interface
The tool accepts no input parameters. A Pydantic model with no fields enforces this, so the AI model has no way to specify an employee ID.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes (the tool's input schema has no properties).

### FR3: Asker Identification
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None`, the tool raises `ValueError` with message "Missing asker_id in request metadata".

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes (tool returns an error mentioning "asker").

### FR4: Claims Data Retrieval
The tool reads expense claims from `data/expense_claims.csv` (relative path from project root) and returns only the claims where `employee_id` matches the asker. If the asker is unknown (not in `employees.csv` or has no claims), return an empty list.

**Test:** 
- `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes (E017 sees only EXP-0033).
- `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes (E999 gets an empty list).

### FR5: Newest-First Ordering
Claims are sorted by `submitted_on` date, newest first (descending).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes (E012's claims are EXP-0031 then EXP-0027).

### FR6: JSON Output Format
The tool returns a JSON list of claim objects. Each claim has these fields with exact names from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. Dates are strings in YYYY-MM-DD format. Amounts are formatted strings with rupee symbol (for example "₹650").

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes (all 8 fields present, `expense_date` is "2026-12-07").

### FR7: Tool Description for AI Model
The tool's docstring describes what it returns, the format of each field, that amounts are in rupees, and that it takes no input. This description is what the AI model sees when deciding whether to call the tool.

**Test:** Manual review of the docstring in `server.py`.

### FR8: Logging
When called, the tool logs to stderr (not stdout) the message "get_my_expense_claims called by {asker_id}".

**Test:** Manual inspection of stderr when running `uv run tools_check.py --as E017`.

## Guardrails

### G1: No Cross-Employee Data Leakage
The tool must never return claims belonging to a different employee, regardless of how the AI model phrases its request. This is enforced by:
- The tool accepts zero inputs, so the model cannot specify an employee ID
- `asker_id` comes only from `ctx.request_context.meta`, which the system sets, never the model

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` and manual verification with `uv run tools_check.py --as E017` (shows only EXP-0033) and `--as E012` (shows only E012's two claims).

### G2: No Standard Output Pollution
The MCP server communicates over stdout using JSON-RPC. Any print to stdout breaks the protocol. The tool logs only to stderr.

**Test:** The tool runs successfully through MCP without connection errors.

### G3: Fail Closed on Missing Asker
If `asker_id` is missing from the request metadata, the tool raises an error rather than returning all claims or making an assumption.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes.

## Out of Scope
- **Agent logic:** Part 3b will build the agent that decides when to call this tool. For now, the tool is tested directly with `tools_check.py` and in tests, not through the chat page.
- **Filtering by status or date:** The tool returns all claims. The agent can reason about status when interpreting results.
- **Pagination:** With at most a few claims per employee in the test data, returning all claims at once is acceptable.
- **Validation of employee existence:** Unknown employee IDs return empty lists, which is indistinguishable from "employee exists but has no claims yet."
