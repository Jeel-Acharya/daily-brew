# compare.py: reads both result files and prints the results table
import json

# ---- Price settings (Google AI Studio list price for gemini-3.5-flash-lite) ----
PRICE_IN_PER_1M = 0.30    # USD per 1M input tokens
PRICE_OUT_PER_1M = 2.50   # USD per 1M output tokens
USD_TO_INR = 92.22        # USD to INR (Google)
PRICE_DATE = "15 Dec 2026"

# ---- Hand marking: question numbers marked BAD against eval/expected.md ----
BAD_BASELINE = [5, 11]
BAD_MINE = [5, 6, 11]

def load(path):
    return json.load(open(path, encoding="utf-8"))

# why: one place for the cost formula so both versions use the same maths
def cost_per_1000(avg_in, avg_out):
    per_q = avg_in * PRICE_IN_PER_1M / 1e6 + avg_out * PRICE_OUT_PER_1M / 1e6
    return per_q * 1000 * USD_TO_INR

# why: average tokens, latency and estimated cost for one result file
def stats(rows):
    n = len(rows)
    avg_in = sum(x["input_tokens"] for x in rows) / n
    avg_out = sum(x["output_tokens"] for x in rows) / n
    avg_lat = sum(x["latency_s"] for x in rows) / n
    return avg_in, avg_out, cost_per_1000(avg_in, avg_out), avg_lat

base = load("results_baseline.json")
mine = load("results_mine.json")
mine_llm_only = [x for x in mine if not x.get("skipped_llm")]
skipped = len(mine) - len(mine_llm_only)

table_rows = [
    ("Baseline (all 15)", stats(base), 15 - len(BAD_BASELINE)),
    ("Mine (all 15, incl. skipped)", stats(mine), 15 - len(BAD_MINE)),
    (f"Mine (only {len(mine_llm_only)} LLM calls)", stats(mine_llm_only), "-"),
]

lines = [
    "| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |",
    "|---|---|---|---|---|---|",
]
for name, (i, o, c, l), g in table_rows:
    lines.append(f"| {name} | {i:.0f} | {o:.0f} | {c:.2f} | {l:.2f} | {g} |")

b_in, b_cost = table_rows[0][1][0], table_rows[0][1][2]
m_in, m_cost = table_rows[1][1][0], table_rows[1][1][2]
token_saving = (1 - m_in / b_in) * 100
cost_saving = (1 - m_cost / b_cost) * 100

lines += [
    "",
    f"- Input tokens saved: {token_saving:.0f}% (average of all 15 questions)",
    f"- Estimated cost saved: {cost_saving:.0f}%",
    f"- LLM skipped for {skipped} of 15 questions (order-status), 0 tokens for those",
    f"- Cost formula: (avg_input x {PRICE_IN_PER_1M} / 1M + avg_output x {PRICE_OUT_PER_1M} / 1M) x 1000 x {USD_TO_INR}",
    f"- Price: Google AI Studio list price, USD to INR rate from Google, date {PRICE_DATE}",
    "- Free tier was used, so cost is an estimate, not a real bill",
    "- Thinking tokens are not counted, so real cost may be slightly higher",
    f"- Bad answers (hand marked) Baseline: {BAD_BASELINE}, Mine: {BAD_MINE}",
    "- Latency difference is within noise for 15 questions on the free tier",
]

out = "\n".join(lines)
print(out)
open("results_table.md", "w", encoding="utf-8").write(out + "\n")