# Task 4 – Failure Analysis and Context Strategy

## 1. Objective

The objective of this task is to identify retrieval weaknesses in the HR policy RAG system, analyze the reasons for those weaknesses, and test improvements using retrieval parameters and query rewriting.

## 2. Evaluation Summary

The Task 3 evaluation dataset contained 10 questions.

| Metric | Result |
|---|---:|
| Total questions | 10 |
| Answerable questions | 5 |
| Unanswerable questions | 5 |
| Correct refusals | 5 |
| Refusal accuracy | 100% |

All five unanswerable questions were correctly refused by the system.

## 3. Ten-Question Diagnostic Analysis

| No. | Question | What went wrong / observation | Type | Fix |
|---:|---|---|---|---|
| 1 | What are the employee's responsibilities regarding legal compliance? | Relevant page 30 was not retrieved with top_k=2. | Retrieval Failure | Increase top_k to 4. |
| 2 | What specific employee behaviours are considered misconduct? | The original broad query did not retrieve page 24 in the top 4 results. | Retrieval Failure | Rewrite the query using the section heading or policy vocabulary. |
| 3 | What should employees do if they expect to be absent? | Relevant attendance information was retrieved. | No Failure | No change required. |
| 4 | What are the rules about sharing confidential information? | Relevant confidentiality information was retrieved. | No Failure | No change required. |
| 5 | What disciplinary measures can be taken? | Relevant disciplinary information was retrieved. | No Failure | No change required. |
| 6 | How many casual leave days are employees entitled to each year? | Page 39 was retrieved at rank 1. | No Failure | No change required. |
| 7 | What are the rules for arriving late to work? | Relevant attendance information was retrieved. | No Failure | No change required. |
| 8 | Can employees leave the workplace before scheduled working hours? | Page 20 was missing at top_k=4 but appeared at top_k=5. The generated answer was correct. | Retrieval Failure | Increase top_k to 5 for this query. |
| 9 | Under what conditions can confidential information be disclosed to the public? | Relevant page 22 was retrieved at rank 1. | No Failure | No change required. |
| 10 | What happens when an employee improperly discloses confidential university information? | Page 23 was retrieved at rank 1 and the generated answer was correct. | No Failure | No change required. |

### Diagnostic Summary

- Questions tested: 10
- Retrieval weaknesses identified: 3
- Successful tests: 7
- Generation failures identified in these tests: 0

The diagnostic tests identified retrieval weaknesses rather than ten incorrect generated answers. The successful cases were retained to provide an honest evaluation of system behaviour.

## 4. Bonus Experiments – Retrieval Improvements

### Experiment 1: Increase top_k for legal compliance

Question: What are the employee's responsibilities regarding legal compliance?

- Before: top_k = 2; relevant page 30 was not retrieved.
- After: top_k = 4; relevant page 30 was retrieved.

Result: Increasing the number of retrieved chunks improved retrieval.

### Experiment 2: Section-heading and policy-vocabulary query rewriting

Question: What specific employee behaviours are considered misconduct?

- Before: The original broad query did not retrieve page 24 in the top 4 results.
- Section-heading rewrite: Page 24 was retrieved at rank 3.
- Policy-vocabulary rewrite: Page 24 was retrieved at rank 1.

Result: Query rewriting improved retrieval relevance. The two rewrites are alternative approaches to the same retrieval problem.

### Experiment 3: Increase top_k for early departure

Question: Can employees leave the workplace before scheduled working hours?

- Before: top_k = 4; page 20 was not retrieved.
- After: top_k = 5; page 20 was retrieved.
- Generation: The resulting answer correctly identified the workday attendance rule and the approval exception.

Result: Increasing top_k from 4 to 5 retrieved the missing attendance information and supported a correct answer.

### Negative Experiment: Smaller chunk size

- Original chunk size: 512 characters.
- New chunk size: 256 characters.
- Original number of chunks: 102.
- New number of chunks: 222.
- Result: Page 24 was still not retrieved in the top 4 for the tested misconduct query.

Conclusion: Smaller chunks did not automatically improve retrieval. Chunk size should be evaluated together with query wording and retrieval settings.

## 5. Retrieval Failure vs Generation Failure

**Retrieval failure:** The relevant document chunk is not included in the retrieved context. Increasing top_k or rewriting the query can help.

**Generation failure:** The relevant information is retrieved, but the language model produces an incorrect or unsupported answer. Improving prompt instructions and answer-grounding rules can help.

In the three identified weaknesses, the main problem was retrieval. The tested generation examples produced correct answers after the relevant context was retrieved.

## 6. Full Document vs RAG Context Strategy

The original HR policy PDF contains 54 pages.

The assignment's direct full-document versus RAG comparison is intended for documents with fewer than 20 pages. Since this source document contains 54 pages, that small-document comparison is not applicable to the original document.

**Context strategy:**

- For small documents under 20 pages, sending the complete document may be simpler when it fits within the model's context window and query volume is low.
- For larger documents, RAG is more suitable because it retrieves relevant sections instead of repeatedly sending the entire document.
- RAG can reduce the amount of context sent to the model and support scalable document search.
- Retrieval quality should be monitored using relevant-page checks and answer-grounding evaluation.

## 7. Final Conclusion

The Task 4 experiments identified three distinct retrieval weaknesses and tested improvements using top_k adjustment and query rewriting.

Increasing top_k improved retrieval for legal compliance and early departure questions. Query rewriting improved retrieval of misconduct information. The smaller chunk-size experiment did not improve the tested retrieval result.

The diagnostic evaluation also confirmed seven successful tests and correct answers in the tested generation examples.

The experiments demonstrate that reliable RAG performance depends on chunking, retrieval settings, query wording, and grounded answer generation.
