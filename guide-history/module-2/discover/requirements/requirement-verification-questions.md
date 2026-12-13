# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include the rule's own heading line (e.g., "### FIN-001 Meals") or only the content that follows?

**Options:**
A. Include the heading in the text field
B. Exclude the heading from the text field (only the content between this heading and the next)
C. Include it only in full_content, not in text
D. Other (please describe)

**Recommended:** B - The docstring says "text runs from the end of its heading", and the test checks that FIN-001 text has "2,500" but not "FIN-003", which confirms text should be only the content between headings.

[Answer]: B

---

## Question 2: Whitespace handling in rule text
How should leading and trailing whitespace be handled in a rule's text field?

**Options:**
A. Keep all whitespace exactly as it appears
B. Strip leading and trailing whitespace from the entire text
C. Strip only leading whitespace
D. Other (please describe)

**Recommended:** B - The docstring says "with spaces trimmed", which typically means strip both leading and trailing whitespace.

[Answer]: B

---

## Question 3: Empty or malformed rules
If the handbook has a heading that matches RULE_ID_PATTERN but has no content before the next heading (or end of file), should we:

**Options:**
A. Include it with empty text field
B. Skip it entirely
C. Raise an error
D. Other (please describe)

**Recommended:** A - The handbook is given and clean, but being defensive means including all matched headings, even if empty.

[Answer]: A

---

## Question 4: Score calculation precision
The score is "1 minus the cosine distance". Should we clamp negative scores to 0, or can Chroma return distances outside [0, 1]?

**Options:**
A. Clamp the score to [0, 1] using max(0, min(1, score))
B. Trust Chroma always returns distance in [0, 1], no clamping needed
C. Only clamp to [0, inf) since cosine distance is non-negative
D. Other (please describe)

**Recommended:** A - The requirement says "kept between 0 and 1", which means we should actively ensure this range even if Chroma is well-behaved.

[Answer]: A

---

## Question 5: Order of rule IDs in found_rule_ids
When a reply mentions the same rule ID multiple times (e.g., "FIN-001 covers meals (FIN-001)"), should found_rule_ids return it once or multiple times?

**Options:**
A. Return each ID only once, in order of first mention
B. Return each mention, so duplicates are possible
C. Return each ID once, in the order they appear in passages
D. Other (please describe)

**Recommended:** A - The docstring says "in the order the reply first names them", and the test shows ["FIN-001"] not ["FIN-001", "FIN-001"], confirming unique IDs only.

[Answer]: A

---

## Question 6: Case sensitivity for rule IDs in found_rule_ids
When searching for rule IDs in the reply text, should we match case-sensitively (FIN-001 only) or case-insensitively (fin-001 or Fin-001 also count)?

**Options:**
A. Case-sensitive only (FIN-001)
B. Case-insensitive (FIN-001, fin-001, Fin-001 all match)
C. Normalize both reply and passage IDs to uppercase before matching
D. Other (please describe)

**Recommended:** A - The RULE_ID pattern requires capital letters ([A-Z]+-\d{3}), and handbook rules use uppercase, so we should match exactly as they appear.

[Answer]: A

---

## Assumptions

Based on reading the code and tests, I'm making these assumptions:

1. **The handbook format is stable**: All rules follow the pattern `### **[RULE_ID] [Title]**` exactly as RULE_ID_PATTERN expects.

2. **Chroma query returns results in order**: The collection.query() method returns results best-match-first by default, which we'll preserve.

3. **TOP_K is sufficient**: Even if the handbook has 12 rules, returning only the top 5 (TOP_K=5) is enough for Gemini to answer most questions.

4. **embed_question always succeeds**: Since the given function uses the API key and has no error handling specified, we assume it works or fails fast.

5. **Passage metadata is complete**: Every passage stored by build_index.py has all required fields (rule_id, title, text, source).

6. **Rule IDs are unique**: No two rules share the same ID in the handbook.
