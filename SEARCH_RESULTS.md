# Page search test (measured without the language model)
25 questions, 20 of which have an expected page. Keyword (BM25) search, top 4 passages.
This measures only whether the right page was retrieved, not whether answers are correct.

Baseline for this project (keyword search, 220-word chunks): right page retrieved for 13/20 (easy 8/10, hard 5/10).
The hybrid search run needs the local embedding model, so it has not been measured yet.

Three worst failures and next fix:
1. Semester total questions (Q12, Q13, Q14, Q17) miss pages 25 to 27. Fix: keep each semester table whole, with its heading and total, as one chunk.
2. "In which semester is Machine Learning taught?" (Q9) retrieves appendix pages, not page 18. Fix: run the hybrid test and, if needed, give course structure pages priority.
3. Professional plus Open Elective credits (Q16) retrieves elective syllabi, not page 15. Fix: tag each chunk with its section so summary tables can be preferred over syllabi.
