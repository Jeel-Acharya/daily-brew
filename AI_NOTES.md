# AI_NOTES

I worked with Claude in chat, one small step at a time, and ran and checked everything myself.
Below are 3 places where the AI was wrong or sub-optimal, and 1 decision I made against its suggestion.

## 3 places the AI got it wrong

### 1. It gave me a model that no longer works
- **What went wrong:** The AI wrote `MODEL = "gemini-2.5-flash"` in `llm.py`.
- **How I caught it:** `python baseline.py` crashed with a 404 error saying the model is no longer available to new users.
- **Fix:** I read the error, which named the replacement, and changed the model to `gemini-3.5-flash-lite`. I then took the cost formula prices from the pricing page for this model, not from memory.

### 2. My order-status filter was too broad and hurt quality
- **What went wrong:** The AI's `is_order_status()` skips the LLM when a question has "order" plus a word like "not" or "still". The angry-customer question (Q6: "Worst service! Still no order after 10 days!!") matched, so it got a fixed handover message with less empathy than the baseline's answer.
- **How I caught it:** In the `brewbuddy.py` output, Q6 showed `[]` for retrieved entries, meaning the LLM was skipped. I compared the answer with `eval/expected.md` and marked it bad. Good answers went from 13 to 12.
- **Status:** Not fixed yet. I kept it in the results to stay honest. Next step: detect angry messages separately and send them to the LLM.

### 3. The cost table was wrong in two ways
- **What went wrong:** The first `compare.py` had price and exchange rate set to `0.0`, so the cost column showed 0.00. The formula line printed in the table also had its words in the wrong order (`avg_input x Rs/USD x price`), which does not match the real maths in the code.
- **How I caught it:** I read the printed table and saw 0.00 cost and `x 0.0 INR/USD` in the formula line.
- **Fix:** I looked up the real price (USD 0.30 input, USD 2.50 output per 1M tokens) and the USD to INR rate (92.22), saved the file, and corrected the formula text. Cost is now Rs 36.92 for the baseline and Rs 12.36 for mine, per 1,000 questions.

## 1 decision I made against the AI's suggestion

## 1 decision I made against the AI's suggestion

- **AI's suggestion:** Use Claude chat for planning and also an IDE agent (Antigravity) that writes files directly in the project folder, so there is less copy-paste.
- **What I did:** I did not use the agent. I copied each piece of code from the chat, pasted it into my own files, and ran it myself in the terminal.
- **Why:** I wanted to run and verify every step before moving on. Copy-paste gave me a check point after each file: run it, read the output, compare with what I expected. With an agent that edits files directly, I would have to trust changes I had not run myself.
- **Result:** Because I ran everything myself, I caught real problems: the 404 model error, the cost table showing 0.00, the order-status filter skipping the angry-customer question, and the wrong working folder. I can explain each of them.