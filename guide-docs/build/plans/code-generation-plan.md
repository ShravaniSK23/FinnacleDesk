# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (### **[A-Z]+-\d{3} Title**)
- [x] Extract rule_id (match.group(1)) and title (match.group(2)) from each match
- [x] Store the starting position of each heading (match.start())
- [x] For each rule, slice text from end of its heading to start of next heading (or end of text)
- [x] Strip whitespace from each rule's text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with rule_id, title, text, full_content

**How text slicing works:** When we find a heading at position X, the rule's text starts right after that heading line ends (find the newline after the heading). The text continues until we hit the next heading (or the end of the handbook). We use the positions we saved to slice the text string.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question's vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from the query response dict (distances, metadatas, ids)
- [x] Build passage dicts: zip together the lists, extract fields from metadata, compute score = max(0, 1 - distance)
- [x] Return the list of passages (already in best-first order from Chroma)

**How Chroma query works:** The query() method returns a dict with keys like 'distances', 'metadatas', 'documents', 'ids'. Each value is a list (actually a list of lists, because Chroma supports batch queries). We take the first inner list [0] since we're querying one question. Then we zip the lists together to build our passage dicts.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Return empty list if passages is empty
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build a set of valid IDs from passages: {p["rule_id"] for p in passages}
- [x] Filter reply IDs to keep only those in the valid set
- [x] Remove duplicates while preserving order (use a dict or seen set)
- [x] Return the filtered list

**How deduplication works:** When we see an ID for the first time, we add it to the result list and mark it as seen. When we see the same ID again, we skip it. This preserves first-mention order and removes duplicates in one pass.

---

## Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py` - all 6 tests should pass (1 live test skipped)
- [x] Check the test output for the summary line showing passes

---

## Step 5: Build the index
- [x] Run `uv run build_index.py` to split, embed, and index the handbook
- [x] Verify the output ends with "Rules indexed: 12"

---

## Step 6: Test with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in the citations
- [x] Verify only rules the reply mentions appear in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (it's made up)

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py` - all checks should pass

---

## Implementation Notes

**Why this order?** The three functions are interdependent: split must work before we can build the index, search needs the index to query, and found_rule_ids uses the passages search returns. So we implement them in sequence.

**What about edge cases?**
- Empty passages list: found_rule_ids returns []
- No matching IDs: found_rule_ids returns []
- Negative cosine distance: max(0, ...) clamps to 0
- Last rule in handbook: text slicing handles it (goes to end of text)

**How to debug if tests fail:**
- Check test_module2.py to see what the test expects
- Print intermediate values (matches, positions, passages, IDs)
- Verify against the saved handbook (handbook/finance-policy.md)
