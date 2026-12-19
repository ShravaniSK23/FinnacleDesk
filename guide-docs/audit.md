# G.U.I.D.E. Audit Trail - Module 3a

## Start, 2026-12-19T05:25:34Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code: `server.py` with the `search_handbook` pattern, `mcp_runtime.py` showing how asker_id flows through _meta, the test file showing all the checks, and the data files.

**Decision:** Starting Module 3a. This is a new module. The desk already answers handbook questions (Modules 1 and 2). Now adding a tool that returns an employee's own expense claims, with security enforced by reading asker_id from the system context, never from the AI model's arguments.

## Requirements, 2026-12-19T05:41:35Z
**Student said:** "answered the questions, proceed"
**Done:** Received answers to all 6 verification questions.
**Decision:** Answers are A, A, A, C, A, B. Note: Tests require snake_case field names (claim_id, not claimId), so proceeding with snake_case to pass locked tests. Amount format choice C (with ₹ symbol) noted but will verify if compatible with tests.

## Execution Plan, 2026-12-19T05:43:35Z
**Student said:** "proceed"
**Done:** Requirements approved. Writing execution plan.
**Decision:** Proceeding to execution plan stage.

## Code Generation Plan, 2026-12-19T05:45:46Z
**Student said:** "proceed to code generation plan"
**Done:** Execution plan approved. Writing code generation plan.
**Decision:** Moving to code generation plan stage.

## Code and Test Run, 2026-12-19T05:51:32Z
**Student said:** "proceed with code"
**Done:** Code generation plan approved. Writing code.
**Decision:** Implementing the tool in server.py.

## Finish, 2026-12-19T06:05:37Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** All tests pass. Tool implemented: reads asker from system context, filters claims by employee_id, sorts newest first, formats amounts with ₹, returns JSON. Security enforced by zero-input model.
**Decision:** Preparing for commit: updating guide-state.md, checking for keys in staged files, then committing.
