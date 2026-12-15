# brewbuddy.py: cheaper version = retrieval (top 3 KB entries) + skip LLM for order status
import glob, re, time, json
from rank_bm25 import BM25Okapi
from llm import call_llm

# why: load each KB file as a separate entry so we can send only the relevant ones
def load_entries():
    entries = []
    for path in sorted(glob.glob("kb/*.txt")):
        entries.append(open(path, encoding="utf-8").read().strip())
    return entries

# why: BM25 needs plain lowercase word lists
def tokenize(text):
    return re.findall(r"\w+", text.lower())

ENTRIES = load_entries()
BM25 = BM25Okapi([tokenize(e) for e in ENTRIES])

# why: pick only the k most relevant entries instead of the whole KB
def retrieve(question, k=3):
    scores = BM25.get_scores(tokenize(question))
    top = sorted(range(len(ENTRIES)), key=lambda i: scores[i], reverse=True)[:k]
    return [ENTRIES[i] for i in top]

# why: order-status questions need no LLM, a fixed handover is free and safe
ORDER_WORDS = ["order", "delivery", "arrived", "awb", "track", "shipped", "parcel"]
HANDOVER = ("I'm sorry for the trouble! Please share your order number and I will "
            "hand this over to our support team, who can check your order status.")

def is_order_status(question):
    q = question.lower()
    return any(w in q for w in ORDER_WORDS) and any(
        w in q for w in ["hasn't", "not", "where", "status", "no order", "never", "still"])

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.
KNOWLEDGE BASE:
{kb}
"""

def answer(question):
    start = time.time()
    if is_order_status(question):
        return {"question": question, "answer": HANDOVER, "input_tokens": 0,
                "output_tokens": 0, "latency_s": round(time.time() - start, 2),
                "retrieved": [], "skipped_llm": True}
    docs = retrieve(question)
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb="\n\n".join(docs)), question)
    return {"question": question, "answer": text, "input_tokens": tok_in,
            "output_tokens": tok_out, "latency_s": round(time.time() - start, 2),
            "retrieved": [d.split("\n")[0] for d in docs], "skipped_llm": False}

if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    results = []
    for q in questions:
        r = answer(q)
        results.append(r)
        print("done:", q, "->", r["retrieved"])
        if not r["skipped_llm"]:
            time.sleep(3)
    json.dump(results, open("results_mine.json", "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")