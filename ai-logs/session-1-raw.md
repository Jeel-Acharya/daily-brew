# AI session log 1: Daily Brew take-home

**Tool:** Claude (chat), one small step at a time. I copied each piece of code into my own files and ran it myself.
**Note:** This file is a step-by-step summary of the session, not a word-for-word transcript. The raw copy-pasted chat is in `session-1-raw.md`.

## Setup
1. Asked Claude to explain the assignment PDF (Part B mandatory, then Part A or C).
2. Chose Part B + Part C (CLI with SQLite, no web page).
3. Created the project folder, ran `git init`, made `kb/`, `eval/`, `ai-logs/`.
   - Problem: AI gave `mkdir kb eval ai-logs`, which fails in PowerShell. Fixed with `mkdir kb, eval, ai-logs`.
   - Problem: I ran `mkdir daily-brew` inside an existing folder, so the project is in `D:\daily-brew\daily-brew`.
4. Got a Gemini API key from Google AI Studio, put it in `.env`, added `.env.example` and `.gitignore`. Checked with `git status` that `.env` is not tracked.
5. Wrote `CLAUDE.md` (project structure, rules, how to run).

## Part B
1. `make_kb.py`: 17 KB entries (5 given, 12 mine), with Hinglish keywords in some entries.
2. `make_eval.py`: 15 questions in `eval/questions.txt` and expected answers in `eval/expected.md`.
3. `llm.py` (shared `call_llm`) and `baseline.py`.
   - Error: `ModuleNotFoundError: dotenv`. Cause: I ran `python3`, which is a different Python. Fix: always use `python`, install with `python -m pip`.
   - Error: `FileNotFoundError: eval/questions.txt`. Cause: I had not run `make_eval.py` yet.
   - Error: 404, model `gemini-2.5-flash` no longer available. Fix: changed to `gemini-3.5-flash-lite`.
4. Baseline result: about 1007 input tokens per question, about 39 output tokens.
5. `brewbuddy.py`: BM25 top-3 retrieval plus a skip-LLM rule for order-status questions.
   - Error: typo `rank-bm2` instead of `rank-bm25`.
   - Error: `brewbuddy.py` did not exist yet when I ran it.
   - Check: retrieved entries for each question looked right, including both Hinglish questions and the heart-condition question (kb-003 and kb-015 found).
   - Problem found: Q6 (angry customer) was also skipped by the order-status filter and got a fixed message.
6. `compare.py` and the results table.
   - Problem: cost showed 0.00 because price and rate were left at 0.0.
   - Looked up price: USD 0.30 input, USD 2.50 output per 1M tokens. USD to INR: 92.22 (checked on Google).
   - Fixed the formula text in the output.
7. Hand marking: Baseline 13/15 (Q5, Q11 bad), Mine 12/15 (Q5, Q6, Q11 bad).

## Final Part B numbers
| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers |
|---|---|---|---|---|---|
| Baseline | 1007 | 39 | 36.92 | 1.04 | 13 |
| Mine (all 15) | 216 | 28 | 12.36 | 1.61 | 12 |

## Part C
1. `partC/generate_data.py`: grows `orders.csv` to 1000 rows and makes `tickets.csv` (seeded).
2. `partC/tool.py`: SQLite with indexes, search by phone / order ID / AWB, suggested reply per status, flags.
3. Ran all commands and checked:
   - `search 9876500011` shows DB10233 first (newest first).
   - Phone, order ID and AWB searches all return the right customer.
   - `flags` shows 148 shipped orders older than 7 days (data is synthetic, so this count is high) and 5 customers with 2 open tickets.
   - `tickets` shows the latest order and a suggested reply for each open ticket.
   - Found a limitation: the reply ignores the ticket text.

## Docs
- Wrote `README.md` (run steps, results table, cost formula, honest notes, Part C, 1 lakh orders answer, next steps).
- Wrote `AI_NOTES.md` (3 AI mistakes, 1 decision against the AI).
- Added `requirements.txt` and `partC/daily_brew.db` to `.gitignore`.

