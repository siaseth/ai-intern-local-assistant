# Ask questions about a document, privately, on your laptop

It answers from one PDF and shows the pages it used. After setup it needs no internet.

**You need:** a Windows or Mac laptop (8 GB memory recommended), a few GB of free space, and internet for setup.
Setup is meant to take about 10 minutes on a fast connection.

## Step 1: Install two free programs
1. Python: https://www.python.org/downloads/ (on Windows, tick **Add python.exe to PATH** on the first screen).
2. Ollama, which runs the AI model: https://ollama.com/download. Open it once after installing.

## Step 2: Download this project
On this GitHub page, click the green **Code** button, then **Download ZIP**. Unzip it.

## Step 3: Open a terminal in the project folder
Open the unzipped folder until you can see `assistant.py`.
- **Windows:** click the address bar, type `cmd`, press Enter.
- **Mac:** open Terminal, type `cd ` (with a space), drag the folder into the window, press Enter.

## Step 4: Set up (first time only)
Copy one line at a time, press Enter, and wait for it to finish.

Windows:
```
py -m pip install -r requirements.txt
ollama pull qwen2.5:1.5b
```
Mac:
```
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5:1.5b
```

## Step 5: Start
Windows: `py assistant.py document.pdf`
Mac: `python3 assistant.py document.pdf`

When you see `Question:`, type your question and press Enter. The first answer may be slow.
Check the answer against the PDF page shown. Press Enter on an empty line to quit.

Next time, only Step 3 and Step 5 are needed (on a Mac, run `source env/bin/activate` first).

## If something goes wrong
| You see | Do this |
|---|---|
| `python` or `py` not found | Reinstall Python and tick the PATH box |
| `ollama` not found | Close the terminal and open it again |
| Connection refused | Open the Ollama app, then retry |
| No such file `document.pdf` | Put the PDF in this folder with exactly that name |

## Test on 25 questions
```
ollama pull nomic-embed-text
py evaluate.py document.pdf before
py evaluate.py document.pdf after
```
Score `correct` and `made_up` (1 or 0) in both results files, then run `py evaluate.py report`.

## Results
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
