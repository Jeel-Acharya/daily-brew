# Daily Brew: Brew Buddy (cheaper assistant + order tool)

Python 3.11, Gemini API (`gemini-3.5-flash-lite`), BM25 retrieval, SQLite.
`CLAUDE.md` is the context file I gave my AI tool (structure, rules, how to run).

## Run in 5 minutes

1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and put your Gemini API key in it
3. `python make_kb.py` and `python make_eval.py` (creates `kb/` and `eval/`)
4. `python baseline.py` (writes `results_baseline.json`)
5. `python brewbuddy.py` (writes `results_mine.json`)
6. `python compare.py` (prints the results table)

Always run from the project root, and use `python`.

## Part B: Making Brew Buddy cheaper

### What I changed and why
- **Retrieval (BM25):** send only the top 3 KB entries instead of the whole KB. In the baseline, almost all of the ~1007 input tokens were KB text, so cutting the KB gives the biggest saving.
- **Skip the LLM for order-status questions:** a fixed handover message, 0 tokens, no risk of made-up answers.
- **Hinglish:** I added Hinglish keywords inside some KB entries, because plain BM25 on English text cannot match "cold brew kitne din chalega?".
- Both versions use the same `llm.py`, so the comparison is fair.

### Results

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |
|---|---|---|---|---|---|
| Baseline (all 15) | 1007 | 39 | 36.92 | 1.04 | 13 |
| Mine (all 15, incl. skipped) | 216 | 28 | 12.36 | 1.61 | 12 |
| Mine (only 13 LLM calls) | 249 | 32 | 14.26 | 1.86 | - |

- Input tokens saved: 79% (average of all 15 questions)
- Estimated cost saved: 67%
- LLM skipped for 2 of 15 questions (order-status), 0 tokens for those
- Bad answers (hand marked against `eval/expected.md`): Baseline Q5, Q11. Mine Q5, Q6, Q11.

### Cost formula
`cost per 1,000 questions = (avg_input x 0.30 / 1M + avg_output x 2.50 / 1M) x 1000 x 92.22`

- Price: Google AI Studio list price for `gemini-3.5-flash-lite`, USD 0.30 input and USD 2.50 output per 1M tokens
- USD to INR: 92.22 (Google), 15 Dec 2026
- Token counts come from the API's own usage numbers, not estimates
- I used the free tier, so this is an estimate, not a real bill
- Thinking tokens are not counted, so the real cost may be slightly higher

### Honest notes
- Quality dropped by one answer (13 to 12). Q6 (angry customer) contains "order" and "no order", so my order-status filter skipped the LLM and sent a fixed message with less empathy than the baseline's answer.
- Q5 (IPL) is bad in both versions: the bot says "not sure" and offers support, but `expected.md` wants a polite "I can only help with Daily Brew questions".
- Q11 (discount) is partly bad in the baseline: it gave BREW15 but missed free shipping and the one-code rule.
- Latency is higher for mine (1.61s vs 1.04s), but 15 questions on the free tier is too small to call this real. I believe the difference is noise.
- Good/bad marking is by hand, with the same rule for both versions.

### Dubai launch (bonus)
Keep one codebase. Put country settings (currency, delivery times, language) in `config/in.json` and `config/ae.json`, and tag each KB entry with `country: IN`, `AE` or `all`. Retrieval filters entries by country, and the system prompt takes currency and language from the config. Arabic is handled by the model plus Arabic KB text. No copy-pasting.

## Part C: "Where is my order?" tool (CLI + SQLite)

### How to run (from the project root)

    python partC/generate_data.py
    python partC/tool.py init
    python partC/tool.py search 9876500011
    python partC/tool.py tickets
    python partC/tool.py flags --today 2026-11-27

- **Search:** phone, order ID or AWB gives all orders of that customer, newest first.
- **Suggested reply:** the latest order's status picks a template. Support can edit it before sending.
- **Flags:** shipped more than 7 days ago and not delivered, and customers with more than 1 open ticket. `--today` is a parameter so results are testable.

### Limitations
- Data is synthetic, so the stuck-order count (148 of 1000) is high. It depends on the generator weights.
- There is no shipped_at column, so "shipped more than 7 days ago" counts from the order date.
- The reply uses only order status, not the ticket text, so a refund request on a delivered order gets a generic reply. That is why it is editable.

### Would search stay fast at 1 lakh orders?
Yes. Without an index SQLite scans every row (O(n)). I added a unique index on order_id and indexes on customer_phone and awb. A B-tree index makes a lookup O(log n), which is still milliseconds at 1 lakh rows.

## What I would do next with another week
- Bigger test set (50+ questions) and an LLM as judge
- Detect angry customers separately so they get an empathetic LLM reply instead of the fixed message
- Embeddings or hybrid search for better Hinglish
- Make ticket replies read the ticket text, not only the order status
- Dubai setup with country config and country-tagged KB entries
- Optional small web page: chat box plus support tab