# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, where exactly does each rule's text end?

A. At the next rule heading (e.g., "### **FIN-003 Submission deadline**")  
B. At the next section heading (e.g., "## **Who approves a claim**")  
C. At the next rule heading OR section heading, whichever comes first  
D. Other (please describe)

**Recommended:** C  
**Why:** The handbook has both rule headings and section headings. A rule's text should stop at the next heading of any kind, so FIN-001's text doesn't swallow the section heading "## **Automatic approval**".

[Answer]: C. At the next rule heading OR section heading, whichever comes first.

---

## Question 2: Scoring passagse
Chroma returns a "distance" for each passage. How should we convert that to the 0-to-1 score the handler expects?

A. score = distance (use Chroma's value as-is)  
B. score = 1 - distance  
C. score = max(0, 1 - distance)  
D. Other (please describe)

**Recommended:** C  
**Why:** Cosine distance is typically between 0 (same direction) and 2 (opposite direction). Score = 1 - distance gives 1 for perfect match, 0 for orthogonal vectors, and negative for opposite vectors. The max(0, ...) clamps negative scores to zero.

[Answer]: C. score = max(0, 1 - distance)

---

## Question 3: Finding cited rule IDs
When extracting rule IDs from Gemini's reply, should we use the same pattern as the handbook headings (RULE_ID_PATTERN)?

A. Yes, use RULE_ID_PATTERN to find IDs in the reply  
B. No, use the simpler RULE_ID pattern from handbook_search.py that matches IDs anywhere in text  
C. Write a new pattern specifically for the reply  
D. Other (please describe)

**Recommended:** B  
**Why:** RULE_ID_PATTERN matches headings like "### **FIN-001 Meals**". The reply just says "FIN-001" or "per FIN-001", so we need the simpler pattern that finds IDs anywhere in text, which is already defined in handbook_search.py as `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")`.

[Answer]: B. Use the simpler RULE_ID pattern from handbook_search.py that matches IDs anywhere in text.

---

## Question 4: Order of cited IDs
When the reply mentions the same rule ID multiple times (e.g., "FIN-001 says ₹2,500 (FIN-001)"), should found_rule_ids() return it once or twice?

A. Once, in order of first mention  
B. Once for each mention, preserving duplicates  
C. Once, in the order they appear in the passages list  
D. Other (please describe)

**Recommended:** A  
**Why:** The docstring says "in the order the reply first names them", which means each ID appears once, in the order it was first mentioned. This makes the citations list clean and matches the test expectation.

[Answer]: A. Once, in order of first mention.

---

## Question 5: Empty search results
If the handbook search returns no passages (empty list), what should found_rule_ids() return?

A. Empty list []  
B. All rule IDs mentioned in the reply, even if not found  
C. Raise an error  
D. Other (please describe)

**Recommended:** A  
**Why:** If the search found nothing, there are no valid sources, so the citations should be empty. The handler already handles this case by not adding a "citations" field when the list is empty.

[Answer]: A. Empty list [].

---

## Question 6: Whitespace in rule text
When extracting a rule's text, should we strip leading/trailing whitespace from each rule's text?

A. Yes, strip whitespace from each rule's text  
B. No, keep all whitespace exactly as it appears  
C. Strip only leading whitespace  
D. Other (please describe)

**Recommended:** A  
**Why:** The docstring says "with spaces trimmed". Clean text is easier to work with and embeds better. Leading/trailing whitespace in the extracted text serves no purpose.

[Answer]: A. Yes, strip whitespace from each rule's text.

---

## Assumptions

Based on the task description and existing code, I'm assuming:

1. **The handbook format is stable:** All rule headings match RULE_ID_PATTERN exactly (### **[A-Z]+-\d{3} Title**). The pattern is already given and working.

2. **Chroma query returns what we need:** The collection's query() method returns a dict with 'distances', 'metadatas', 'documents', and 'ids' keys, which we can zip together to build our passages.

3. **TOP_K is sufficient:** Searching for the top 5 passages (TOP_K = 5) gives Gemini enough context to answer most questions. The value is already set in handbook_search.py.

4. **Embedding quality is good:** Gemini's embedding model (gemini-embedding-2) with RETRIEVAL_DOCUMENT/RETRIEVAL_QUERY task types produces good quality vectors. This is already implemented in the given code.

5. **Score threshold is handled elsewhere:** The handler decides whether a score is "verified" (≥0.7) or "partial". Our search() function just returns scores; it doesn't filter by threshold.

6. **Full content format is fixed:** Each rule's full_content is `"{rule_id} {title}\n\n{text}"` as specified in the docstring. This is what gets embedded and stored.

If any of these assumptions are wrong, please let me know!
