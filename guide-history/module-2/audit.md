# Module 2 Audit Trail

## Start, 2026-12-18T10:20:05Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-state.md (new module), read existing code (build_index.py, handbook_search.py, handler.py, tests), read saved handbook (12 rules), read Module 1 audit trail for background
**Decision:** Starting Module 2 - preparing requirement verification questions

## Requirements, 2026-12-18T10:35:36Z
**Student said:** "answered and proceed"
**Done:** Read answers to verification questions, wrote requirements.md
**Decision:** Requirements approved - moving to execution plan

## Execution Plan, 2026-12-18T10:37:23Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md
**Decision:** Execution plan approved - moving to code generation plan

## Code Generation Plan, 2026-12-18T10:40:03Z
**Student said:** "proceed with the code generation plan"
**Done:** Wrote code-generation-plan.md
**Decision:** Code generation plan approved - implementing the three functions

## Code and Test Run, 2026-12-18T10:45:55Z
**Student said:** "proceed with the implementation"
**Done:** Implemented split_into_rules(), search(), found_rule_ids(); all tests pass (6 passed, 1 skipped in 2.61s); built index (Rules indexed: 12); meal question cites FIN-001 only; FIN-099 question shows no citations; check.py 8/8 passed
**Decision:** All code and tests complete - ready for student's done checks and approval

## Code and Test Run, 2026-12-18T11:02:44Z
**Student said:** "Done check failed: [Rename-Item chroma_data chroma_data_off, uv run python -c "import gemini_client, handbook_search; handbook_search.search('meal limit')", Rename-Item chroma_data_off chroma_data ] → [i ran these commands and its giving me an error in the terminal]. Please find the cause, fix it, and tell me what you changed."
**Done:** Fixed search() to call open_collection() before embed_question(), so it fails fast with a clear error when index is missing, without making an expensive API call first
**Decision:** Fix verified - tests still pass (6 passed, 1 skipped in 2.46s), check.py 8/8 passed, done check now works correctly

## Finish, 2026-12-18T11:04:14Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 2: answers from the handbook"."
**Done:** Preparing for commit
**Decision:** Moving to Finish stage

## Finish, 2026-12-18T11:04:14Z
**Module 2 Complete**

**Implementation:** Filled three functions to add retrieval-augmented generation (RAG) over the Finance handbook:

1. `split_into_rules(text)` in `build_index.py`: Uses RULE_ID_PATTERN.finditer() to find all rule headings, extracts rule_id and title from each match, slices text from each heading to the next heading (or end of handbook), strips whitespace, and returns a list of dicts with rule_id, title, text, and full_content for embedding. The handbook splits into 12 rules.

2. `search(question)` in `handbook_search.py`: Calls open_collection() first (fails fast if index missing), embeds the question with embed_question(), queries the Chroma collection for TOP_K (5) results, converts cosine distance to 0-1 score (max(0, 1 - distance)), and returns passages best-first with rule_id, title, text, source, and score fields.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: Extracts all rule IDs from Gemini's reply using RULE_ID.findall(), builds a set of valid IDs from passages, filters reply IDs to keep only those found by the search, removes duplicates while preserving first-mention order. Made-up rule IDs like FIN-099 never appear as sources.

**Test Results:**
- `uv run pytest tests/test_module2.py`: 6 passed, 1 skipped in 2.46s
- `uv run build_index.py`: Rules indexed: 12
- `uv run ask.py "What is my meal limit?" --as E012`: Cites FIN-001 only (correctly filters out HR-017 which the reply mentions but search didn't find)
- `uv run ask.py "What does rule FIN-099 say?" --as E012`: No citations (confidence "unsure", note "The answer cites no handbook rule")
- `uv run check.py`: 8/8 checks passed
- Done check (search with missing index): Raises FileNotFoundError immediately without wasting API call

**Files Changed:** 
- `build_index.py`: Implemented split_into_rules()
- `handbook_search.py`: Implemented search() and found_rule_ids()
- `guide-docs/`: All requirements, plans, and audit documents

**What Works:** FinnacleDesk now answers Finance questions from the company handbook instead of Gemini's training memory. The desk searches the handbook for relevant passages, gives them to Gemini as context, and shows only verifiable sources—rule IDs that the search actually found. Made-up rule IDs never appear in citations. The search fails fast with a clear error message when the index is missing, without wasting API calls.

**Ready for commit:** Checking staged files for keys next
