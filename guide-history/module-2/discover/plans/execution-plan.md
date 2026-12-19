# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - implement `split_into_rules(text)`
**What changes:** Fill the function body that currently raises NotImplementedError.

**What it does:** Parse the cleaned handbook text to extract each rule as a separate passage. Use `RULE_ID_PATTERN.finditer()` to find all rule headings, extract the rule_id and title from each match, and slice the text between consecutive headings. Return a list of dicts with rule_id, title, text (stripped), and full_content.

**Why:** The index builder needs individual rules to embed and store. Each rule becomes one searchable passage in Chroma.

---

### 2. `handbook_search.py` - implement `search(question)`
**What changes:** Fill the function body that currently raises NotImplementedError.

**What it does:** Embed the question using `embed_question()`, open the collection with `open_collection()`, query it with the question embedding for TOP_K results, then build a list of passage dicts from Chroma's response, each with rule_id, title, text, source (from metadata) and score (1 minus distance, clamped to 0-1).

**Why:** The handler needs to find relevant handbook passages before asking Gemini. This is the core RAG retrieval step.

---

### 3. `handbook_search.py` - implement `found_rule_ids(reply, passages)`
**What changes:** Fill the function body that currently raises NotImplementedError.

**What it does:** Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in Gemini's reply. Build a set of valid IDs from the passages list. Filter the reply's IDs to keep only those in the valid set, preserving first-mention order and removing duplicates.

**Why:** The handler must show only verifiable sources. This function prevents made-up rule IDs (like FIN-099) from appearing in citations.

---

## Tests to Write

No new test files needed. The locked tests in `tests/test_module2.py` already cover all three functions:
- `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` test splitting
- `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` test searching
- `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` test filtering

---

## What Will NOT Change

**Given files to use as-is:**
- `build_index.py`: everything except `split_into_rules()` body (download, clean, embed, store)
- `handbook_search.py`: the helpers `open_collection()` and `embed_question()`
- `handler.py`: the message handling logic, search integration, and citation building
- `tests/test_module2.py`: the locked test file
- `main.py`, `ask.py`, `check.py`, `ui/`: the server, CLI, and UI

**Library versions:**
- `chromadb` stays at 1.5.9 as pinned in pyproject.toml

**Configuration:**
- `.env` for the API key (never touched or printed)
- TOP_K = 5 in handbook_search.py (already set)
- RULE_ID_PATTERN in build_index.py (already defined)

---

## Work Units

This module has **one work unit:** implement the three functions in order (split, search, filter), then run all tests and success criteria checks.

The functions are interdependent:
1. `split_into_rules()` must work before the index can be built
2. `search()` needs the built index to query
3. `found_rule_ids()` uses the passages that `search()` returns

So we implement them in sequence, test with the locked tests, then verify with the success criteria (build index, ask.py commands, check.py).
