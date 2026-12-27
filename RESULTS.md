# Results
Model: Qwen2.5 1.5B, run locally. One change tested: keyword (BM25) search vs hybrid search.

| Measure | Before: keyword search | After: hybrid search |
|---|---|---|
| Accuracy | 15/25 | 16/25 |
| Easy correct | 7/10 | 8/10 |
| Hard correct | 3/10 | 3/10 |
| Correctly refused | 5/5 | 5/5 |
| Made something up | 9/25 | 8/25 |
| Right page retrieved | 13/20 | 13/20 |
| Average response time (s) | 9.45 | 9.34 |
| Model memory (GB) | 1.17 | 1.56 |

Scored by hand, one run each. Q10 is marked incorrect because the answer left out Sports and Yoga.
Memory is what Ollama reports for loaded models, not total laptop memory.
Hybrid search fixed Q5 and Q11 and broke Q19.

## Three worst failures and next fixes
1. **Semester totals (Q12, Q13, Q14).** Pages 25 to 27 were never retrieved, yet the model gave numbers, such as 15 credits for the first year (correct: 42). Next: keep each semester table whole, with its total.
2. **Machine Learning's semester (Q9).** Both runs said second semester (correct: fourth), after retrieving appendix pages. Next: label passages by section and prefer course structure pages for such questions.
3. **Program Core share (Q15).** Page 15 was retrieved first, but the model still said 55% (correct: about 33%). Next: do arithmetic in code, and compare a larger model under 4 billion parameters.
