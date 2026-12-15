# Daily Brew: Brew Buddy

## Project
Brew Buddy is a customer assistant for Daily Brew (fake D2C coffee brand).
Goal: make it cheaper than baseline.py without making answers worse,
and prove it with measured numbers.

## Structure
- kb/             knowledge base, one entry = one file
- eval/           questions.txt (15 questions) and expected.md
- baseline.py     company starter code. DO NOT CHANGE.
- brewbuddy.py    my improved version (retrieval + order-status skip)
- compare.py      runs both versions and builds the results table
- partC/          Where is my order tool (SQLite)

## Rules
- Never put API keys in code. Load from .env (GEMINI_API_KEY).
- Token counts must come from the API response. Never estimate with len(text)/4.
- Never give medical advice. Tell the customer to consult their doctor.
- Answer only from the knowledge base. If unsure, offer the support team.
- Write one function at a time. Explain it first, then show the code.
- Keep functions small, with a one-line comment saying why it exists.

## How to run
python baseline.py
python brewbuddy.py
python compare.py
