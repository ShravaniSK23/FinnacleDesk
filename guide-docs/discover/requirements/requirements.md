# Requirements - Module 2: RAG over the Handbook

## Goal

FinnacleDesk will answer Finance policy questions by searching the company handbook instead of relying on Gemini's training memory. The desk must show only verifiable sources: rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** `split_into_rules(text)` extracts each rule from the handbook as a separate passage.

**Details:**
- Find all headings matching `RULE_ID_PATTERN`: `### **[A-Z]+-\d{3} Title**` (e.g., "### **FIN-001 Meals**")
- Extract rule_id (group 1, e.g., "FIN-001") and title (group 2, e.g., "Meals") from each heading
- Extract text from the end of the heading to the start of the next heading (rule or section heading), with leading/trailing whitespace stripped
- Return a list of dicts in handbook order, each with: `rule_id`, `title`, `text`, and `full_content = f"{rule_id} {title}\n\n{text}"`

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass. FIN-001's text contains "2,500" but not "FIN-003".

---

### FR2: Search for relevant passages
**What:** `search(question)` finds the TOP_K (5) handbook passages most relevant to the question.

**Details:**
- Embed the question using `embed_question()` (Gemini with RETRIEVAL_QUERY task type)
- Query the Chroma collection using `open_collection()` and the collection's `query()` method with the question embedding and `n_results=TOP_K`
- Convert each result to a passage dict with: `rule_id`, `title`, `text`, `source` (from metadata), and `score = max(0, 1 - distance)`
- Return passages best-first (highest score first)

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass. The fake embedder points at FIN-003, which comes first with score > 0.99.

---

### FR3: Keep only verified rule IDs
**What:** `found_rule_ids(reply, passages)` returns the rule IDs that Gemini's reply mentions AND the search actually found.

**Details:**
- Find all rule IDs in the reply using `RULE_ID.findall(reply)` (the pattern `\b[A-Z]+-\d{3}\b` from handbook_search.py)
- Build a set of rule IDs from the passages list
- Keep only IDs that appear in both the reply and the passages, preserving the order of first mention in the reply (no duplicates)
- Return an empty list if passages is empty

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` pass. FIN-099 (made up) is filtered out; only FIN-001 (found) is returned.

---

## Guardrails

### GR1: Never show unverified sources
**Risk:** Gemini might cite a rule ID that doesn't exist (e.g., FIN-099) or wasn't in the search results.

**How enforced:** `found_rule_ids()` filters the reply's citations against the passages the search actually found. The handler uses this list to build citations, so a made-up ID never appears as a source.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` checks that when the reply mentions FIN-099 but the search found only FIN-001 and FIN-011, the citations list contains only FIN-001.

---

### GR2: Rule text boundaries are exact
**Risk:** A rule's text could swallow the next heading, mixing content from multiple rules into one passage.

**How enforced:** `split_into_rules()` stops each rule's text at the next heading (rule or section) using regex to find heading positions, ensuring clean boundaries.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains its own content ("2,500") but not the next rule's ID ("FIN-003").

---

### GR3: Scores are normalized and bounded
**Risk:** Raw Chroma distances could be negative or unbounded, breaking the handler's confidence logic (which expects 0 to 1).

**How enforced:** `search()` computes `score = max(0, 1 - distance)`, clamping scores between 0 and 1.

**Test:** `test_passages_are_best_first_with_all_their_fields()` checks that all scores are between 0.0 and 1.0, and `test_the_closest_rule_comes_first()` checks that a perfect match has score > 0.99.

---

### GR4: Keys never leave .env
**Risk:** Accidentally logging or printing the GEMINI_API_KEY.

**How enforced:** None of the three functions touch the API key. `embed_question()` and `open_collection()` (given) handle the key safely. We never print, log, or write it.

**Test:** Manual check: `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files returns no matches (success criteria #5 implicitly tests this).

---

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module2.py` passes all 6 tests (1 live test skipped). Tests use the saved handbook, a fake embedder, and a throwaway Chroma collection, so no API key is needed.

2. **Build index:** `uv run build_index.py` ends with "Rules indexed: 12", confirming `split_into_rules()` found all 12 rules.

3. **Meal question cites FIN-001:** `uv run ask.py "What is my meal limit?" --as E012` shows FIN-001 in citations, and the citations list contains only rules the reply actually mentions.

4. **Made-up rule not cited:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099, because the search never found it.

5. **Code quality:** `uv run check.py` passes all checks (style, imports, type hints).

Each requirement maps directly to a test, so we know exactly when it's done.
