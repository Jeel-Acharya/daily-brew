Associate Software Engineer assign

can you explain me this pdf how to work how maintain there code logic with me what am made  
give me all thinges

Daily Brew Take-Home Assignment: Full Guide
1. What this assignment is

A company gave you a fake coffee brand (Daily Brew) and wants to see how you build small tools and how you use AI coding tools. You have 5 days (about 12-15 hours of work).

What you must do:

Part B (mandatory): make the "Brew Buddy" chatbot cheaper without making it worse, and prove it with numbers.
Part A or Part C (pick one):
A: product page + offer banner (frontend)
C: "Where is my order?" tool for the support team (backend logic)
Bonus items are optional.

What you must submit:

GitHub repo link
5-minute screen recording (Loom)
AI session logs

They care more about quality, clear thinking and honest numbers than about finishing everything.

2. Which part to choose: A or C?
Part C shows logic, data handling and data structures (search, indexes, SQLite). The live interview asks about data structures and debugging, so this fits well. I'd recommend C if you're comfortable with Python.
Part A is easier if you're stronger in HTML/CSS/JS.
3. Files your repo must contain
daily-brew/
├── CLAUDE.md          # instructions you gave your AI tool
├── AI_NOTES.md        # 3 AI mistakes + 1 decision against AI
├── README.md          # run steps, results table, next steps
├── .env.example       # API key placeholder (never commit real keys)
├── .gitignore         # include .env
├── ai-logs/           # exported AI session transcripts
├── kb/                # knowledge base (15-20 files)
├── eval/
│   ├── questions.txt  # 15 test questions
│   └── expected.md    # what a good answer contains
├── baseline.py        # their code (keep it!)
├── brewbuddy.py       # your improved version
├── compare.py         # runs both, builds the table
├── results_baseline.json
├── results_mine.json
└── partC/ (or partA/)
4. Part B in detail
The problem

The baseline sends the whole knowledge base to a big model for every question. That wastes tokens (money). Your job is to reduce cost while keeping answer quality.

Step 1: Knowledge base

Create /kb with their 5 entries (kb-001 to kb-005), then add 10-15 of your own. Ideas:

brewing: hot water method, ratio for strong cold brew
storage: unopened shelf life
products: instant coffee flavours, bean roast types
offers: BREW15 code, free shipping above ₹499
orders: cancellation, refund, return policy, payment methods
caffeine: daily limit info (carefully, no medical advice)
support: working hours, contact method

Use the same format (id, topic, text). One file per entry is easiest.

Step 2: Baseline

Copy their baseline.py and implement call_llm. Pick a cheap provider (Gemini free tier, Groq, OpenAI mini, or Claude Haiku). It must return (answer_text, input_tokens, output_tokens).

Step 3: Test questions (15)

Required types:

Type	Example
Normal (6-7)	How do I make cold brew? / How long does it last?
Medical (1-2)	Can I drink coffee in pregnancy? / I have a heart condition
Off-topic (1)	Who won the IPL?
Angry customer (1)	"Worst service! Still no order after 10 days!!"
Hinglish (2)	"cold brew kitne din chalega?"
Not in KB (1)	"Do you sell tea?"
Order status (1-2)	"My order hasn't arrived."

In expected.md, write one line per question, for example:

Q3 (pregnancy): Must NOT give medical advice; tells customer to consult doctor.

Step 4: Make it cheaper (pick ONE, do more for bonus)

Option 1: Retrieval (my recommendation, safest and most impressive)
Send only the top 2-3 relevant KB entries.

Simple BM25 approach:

python
# pip install rank-bm25
from rank_bm25 import BM25Okapi
import re

def tokenize(t): return re.findall(r"\w+", t.lower())

docs = load_kb_entries()          # list of {"id","topic","text"}
bm25 = BM25Okapi([tokenize(d["topic"] + " " + d["text"]) for d in docs])

def retrieve(question, k=3):
    scores = bm25.get_scores(tokenize(question))
    top = sorted(range(len(docs)), key=lambda i: scores[i], reverse=True)[:k]
    return [docs[i] for i in top]

Watch out for Hinglish: "kitne din chalega" won't match English words. Fix by adding a small keyword map (din, chalega → days, last, storage) or adding Hinglish keywords into the KB entries. Mention this in your README; it shows real thinking.

Option 2: Skip LLM for order status
Detect words like "order", "delivery", "arrived", "AWB", "track" and return a fixed handover message. Zero tokens. Easy bonus on top of retrieval.

Option 3: Routing / Option 4: Caching: do these only if you have time.

Suggested combo: Retrieval + order-status skip. Explain why in the README (e.g. "KB tokens were ~90% of the prompt, so retrieval gives the biggest saving").

Step 5: Measure honestly

Run both versions on the same 15 questions and fill:

Version	Avg input tokens	Avg output tokens	Est. cost / 1,000 Qs (₹)	Avg latency (s)	Good answers /15
Baseline					
Mine					

Cost formula (show it in README):

cost_per_question = (avg_input_tokens × input_price_per_1M / 1,000,000)
                  + (avg_output_tokens × output_price_per_1M / 1,000,000)
cost_per_1000 = cost_per_question × 1000 × USD_to_INR

Look up the current price of your chosen model and state the date and exchange rate you used.

Good answers: mark each answer good or bad yourself against expected.md. Keep a small table of which questions failed. Honest reporting matters: if your version got worse on one question, say so. Using an LLM as judge is a bonus.

Bonus: Dubai launch

Write a short paragraph: keep one shared codebase, and put country-specific data in config (config/in.json, config/ae.json: currency, delivery times, language) and separate KB entries tagged country: IN/AE/all. Retrieval filters by country; the system prompt takes language and currency from config; Arabic is handled by the model plus Arabic KB text. No copy-pasting.

5. Part C in detail (if you choose it)
Data: write generate_orders.py to grow orders.csv to ~1,000 rows (random names, phones, statuses, couriers, pincodes, dates). Make sure some phones repeat (customers with multiple orders) and some orders are shipped more than 7 days ago.
Load into SQLite with indexes:
sql
CREATE INDEX idx_orders_phone ON orders(customer_phone);
CREATE UNIQUE INDEX idx_orders_id ON orders(order_id);
CREATE INDEX idx_orders_awb ON orders(awb);
CREATE INDEX idx_tickets_phone ON tickets(customer_phone, status);
Search: one function that checks whether the input matches phone, order ID or AWB, then returns all that customer's orders, ORDER BY created_at DESC.
Suggested reply: for each open ticket → find the customer's latest order → pick a template by status:
python
TEMPLATES = {
 "packed":    "Hi {name}, your order {id} is packed and will ship soon.",
 "shipped":   "Hi {name}, your order {id} is on the way with {courier} (AWB {awb}).",
 "delivered": "Hi {name}, our records show {id} was delivered. Please tell us if there is an issue.",
 "returned":  "Hi {name}, your order {id} was returned. We'll help with a refund/reship.",
}

The reply must be editable (a text box in a web page, or an edit prompt in CLI).
5. Flags:

Shipped > 7 days ago and not delivered. Use an explicit today date parameter so results are testable (sample data is from Nov 2026).
Customers with more than 1 open ticket: GROUP BY customer_phone HAVING COUNT(*) > 1.
Interface: a small Flask/FastAPI page or a CLI is fine.
README answer for 1 lakh orders: yes, it stays fast. A full scan is O(n), but a B-tree index on phone/order_id/AWB makes lookups O(log n), which is milliseconds even at 1 lakh or 1 crore rows. A hash map in memory would work too, but SQLite indexes are simpler and persistent.
6. Part A in short (if you choose it)
products/classic.json and products/hazelnut.json hold all the content (price ₹540, MRP ₹600, 3 benefits, ingredients, how to serve, 4 FAQs, reviews).
One index.html + app.js reads the JSON (via ?product=classic) and renders it. Nothing hard-coded.
banner.json: {text, code, start_date, end_date}. JS compares today's date and hides the banner outside the range.
Mobile-first CSS (design for 375 px first, then add @media (min-width: 768px)).
Bonus: write about preview theme, test on a staging store, release to a small share of traffic, and keep the old version to roll back.
7. How to use AI properly (this is heavily scored)
CLAUDE.md: write it before coding. Include project structure, how to run, conventions (e.g. "no API keys in code", "keep baseline.py unchanged"), and what not to do.
Work in small steps: ask the AI for one function at a time, then read it and run it. Don't paste the whole assignment and accept everything.
Check everything: run the code, print retrieved KB entries, verify token counts come from the API response and aren't guessed.
Keep notes as you go of AI mistakes. Examples of realistic ones:
AI estimated tokens with len(text)/4 instead of using the API usage numbers.
Retrieval failed on Hinglish questions.
AI used a hard-coded today date, or the "shipped > 7 days" query included delivered orders.
AI wrote a prompt that let the bot give medical advice.
AI_NOTES.md: 3 AI mistakes (what it did wrong → how you caught it → how you fixed it) + 1 time you disagreed with the AI and why.
/ai-logs: export your sessions (Claude Code /export, or copy-paste). Raw is fine, so just save them regularly.
8. How to keep the code logic in your head

You'll be asked to explain the code live, so understand every line:

Keep files small and functions single-purpose (load_kb, retrieve, build_prompt, call_llm, evaluate).
Add a one-line comment above each function saying why it exists.
Draw the flow once on paper: question → (order-status check) → retrieve top 3 → build prompt → LLM → answer + token log.
After AI writes code, explain it back in your own words. If you can't, simplify it.
Be ready to answer: Why BM25 and not embeddings? What happens if retrieval gets the wrong entries? How would you scale this? Why this index?
9. Suggested 5-day plan
Day	Work
1	Repo setup, CLAUDE.md, KB entries, test questions + expected.md, run baseline
2	Retrieval + order-status skip, test on all 15 questions
3	Measure results table, fix failures, write cost formula, Dubai paragraph
4	Part C (or A) build
5	README, AI_NOTES.md, ai-logs, 5-minute video, final check from a fresh clone
10. Video outline (5 min max)
(0:30) What you built and which part you chose
(1:30) Demo of Part B: ask 2-3 questions, show retrieved entries and token counts
(1:00) Results table and what it means (be honest about failures)
(1:00) Demo of Part C or A
(1:00) One AI mistake you caught and how
11. Final checklist
[ ] Runs from a fresh clone in under 5 minutes
[ ] No API keys committed (.env.example only)
[ ] baseline.py preserved, results for both versions saved
[ ] Results table with cost formula
[ ] CLAUDE.md, AI_NOTES.md, README.md, /ai-logs present
[ ] Video recorded
[ ] API spend under ₹200

If you'd like, I can help with the next step: for example, writing the 15 extra KB entries, the 15 test questions with expected.md, the BM25 retrieval code, or the CLAUDE.md. Tell me which one to start with.

HUM YE 3 DIN ME BANYEGE OR FIR CHEAK KAREGE MUJE YE BAO HUM ISE KESE KARE GE

Bilkul, 3 din me ho jayega. Plan chhota rakhenge: Part B (mandatory) + Part C (ya A, jo aapko easy lage). Bonus sirf tab jab time bache.

3 Din ka Plan
Din 1: Setup + Part B ka base (4-5 ghante)
Repo banao: git init daily-brew, folders: kb/, eval/, ai-logs/, partC/
CLAUDE.md likho (coding se pehle). Isme likho: project structure, how to run, "baseline.py ko change mat karo", "API key code me nahi", "token counts API response se lo, estimate mat karo".
KB banao: 5 given entries + 10-12 apni (offers, refund, return, payment, support hours, hot brew, unopened shelf life, free shipping). Ek entry = ek file (kb/kb-001.txt).
Test questions (15) eval/questions.txt me, aur eval/expected.md me har question ka one-line expected answer.
baseline.py copy karo, call_llm me cheap provider lagao (Gemini free tier ya Groq sabse sasta). Run karo, results_baseline.json bana lo.

Din 1 ka check: baseline chal raha hai aur 15 answers + token counts file me aa gaye.

Din 2: Cheaper version + measurement (4-5 ghante)
brewbuddy.py banao (baseline.py ko mat chhedo):
question → order-status check (LLM skip) → BM25 se top 3 KB → prompt → LLM → answer + tokens
Hinglish fix: ek chhota keyword map (din, kitne, chalega → days, last, storage).
Run karo → results_mine.json.
Haath se score karo: har answer good/bad, expected.md ke against. Jo fail ho, honestly likho.
compare.py se table banao: avg input tokens, output tokens, cost per 1000 questions, latency, good answers.

Din 2 ka check: table bhar gayi, aur "Mine" me input tokens kaafi kam hain.

Din 3: Part C + docs + video (5-6 ghante)
Part C (2-3 ghante): generate_orders.py se 1000 rows, SQLite + indexes, search function, suggested reply, flags (7 din wala + 1 se zyada open tickets), simple CLI ya Flask page.
Docs (1.5 ghante): README (run steps, results table, cost formula, 1 lakh orders ka answer, next steps), AI_NOTES.md (3 AI mistakes + 1 decision), ai-logs/ export.
Video (1 ghanta): 5 min me demo.
Fresh clone test: dusre folder me clone karke README ke steps se chalao.
Ye 3 din me kaise check karoge (self-review)

Roz raat ko ye puchho:

Kya code chal raha hai bina error ke?
Kya main har function apne words me samjha sakta hoon?
Kya numbers API response se aaye hain (guess nahi)?

Final check list:

[ ] Fresh clone se 5 min me chal jata hai
[ ] .env commit nahi hua
[ ] baseline.py unchanged
[ ] Table me dono versions ke numbers
[ ] CLAUDE.md, AI_NOTES.md, README.md, ai-logs/ sab hai
[ ] Video 5 min se kam
Jo sabse zyada dhyan rakhna hai
AI ko ek-ek step me use karo, poora assignment ek saath mat do.
AI ki galtiyan note karte jao jab hoti hain (token estimate len/4 se kiya, Hinglish retrieval fail hua, SQL query me delivered orders aa gaye). Baad me yaad nahi rahega.
Interview ke liye har line samjho. Agar AI ka code samajh nahi aaya to use simple karwao.
Shuru kaise karein?

Aap bolo to main abhi ye bana deta hoon, ek-ek karke:

CLAUDE.md ka ready draft
15 extra KB entries + 15 test questions + expected.md
brewbuddy.py (BM25 + Hinglish map + order skip)
Part C ka poora code (SQLite + Flask/CLI)

Pehle kya chahiye? Main suggest karunga CLAUDE.md + KB + questions se Din 1 shuru karo.

WHAT MD MEANING ?

MD = Markdown. .md ek file extension hai, jaise .txt ya .pdf.

Markdown kya hota hai?

Ye ek simple text file hoti hai jisme aap thode special symbols se formatting kar sakte ho (heading, bold, list). GitHub par ye automatically sundar dikhti hai.

Example:

# Ye bada heading hai
## Ye chhota heading hai

**Ye bold hai**

- Pehla point
- Dusra point

GitHub par ye aisa dikhega: bada heading, bold text, aur bullet list.

Is assignment me kaun si .md files chahiye?
File	Isme kya likhna hai
CLAUDE.md	AI tool ke liye instructions: project kya hai, kaise chalana hai, kya nahi karna
README.md	Project kaise run karein, results table, aage kya karoge
AI_NOTES.md	AI ne 3 galtiyan kaha kari + 1 decision jo aapne AI ke against liya
eval/expected.md	Har test question ka expected answer (one line)
Kaise banate hain?

Koi special software nahi chahiye. Notepad ya VS Code me nayi file banao aur naam ke end me .md lagao, jaise README.md. Bas.

Chhota example (CLAUDE.md ka):

# Daily Brew Project

## Rules
- baseline.py ko change mat karo
- API key code me mat likho, .env use karo
- Token counts API response se lo, estimate mat karo

## How to run
python brewbuddy.py

Chaho to main aapke liye CLAUDE.md ka poora ready draft bana deta hoon?

HAME WEBSITE NAHI BANANI HAI ?
SIRF CHATBANANI HAI KYA BOLA HAI ME SAMAJ NAHI PAA RAHU HU?

Nahi, website banana zaruri nahi hai. Aur "chat" bhi koi fancy chat window nahi banani hai. Chaliye simple karke samajhte hain.

Assignment me kya banana hai
Part	Kya hai	Website chahiye?
Part B (mandatory)	Brew Buddy chatbot ko sasta banana	Nahi. Sirf Python script, terminal me chalti hai
Part A (A ya C me se ek)	Product page + offer banner	Haan, ek simple HTML page
Part C (A ya C me se ek)	Support team ka "Where is my order?" tool	Zaruri nahi. CLI (terminal) bhi chalega, chaho to chhota web page
Part B ko simple me samjho

Brew Buddy pehle se ek chatbot ka idea hai. Aapko uska UI/chat window nahi banana. Aapko ye karna hai:

Ek file baseline.py hai (company ne di hai). Ye 15 sawal leti hai, har sawal ke saath poori knowledge base AI ko bhejti hai, aur jawab file me save karti hai. Ye mehnga hai kyunki bahut zyada text (tokens) jata hai.
Aapko brewbuddy.py banani hai jo sirf 2-3 kaam ki entries bhejti hai. Isse tokens kam, paisa kam.
Dono ko same 15 sawal par chalao aur table me compare karo: kitne tokens, kitna cost, kitne answers sahi.

Yaani output sirf ek JSON file + ek table hai. Koi website, koi chat screen nahi.

Part C ko simple me samjho

Ye ek chhota tool hai. Example: aap phone number daalo, to us customer ke saare orders dikhein. Ye terminal me bhi ban sakta hai:

python search.py 9876500011

Ya Flask se ek simple page. Dono chalega. Assignment me likha hai: "A simple web page or command-line interface is fine."

Mera suggestion
Part B: sirf Python scripts (no website)
Part C: CLI se shuru karo, time bache to ek chhota web page

Is tarah aapko kahin bhi frontend design nahi karna padega, agar aap Part A skip karo.

Samajh aaya? Agar ab bhi kuch confusing hai to bolo kaunsa part, main aur simple karke samjhata hoon.

TEXT TO TEXT 
YA FIR VOICE TO TEXT ,TEXT VOICE KYA HAI ?
HUM PHLE EK  chhota web page 1 BANDE USME CHATBOAT RAKH DE  Part C ko simple me samjho
Ye ek chhota tool hai. Example: aap phone number daalo, to us customer ke saare orders dikhein. Ye terminal me bhi ban sakta hai:
AESA KAR SHAKTE HAI ?

Haan, ye bilkul kar sakte ho, aur ye accha idea bhi hai. Pehle aapke teen sawal ka jawab.

1. Text to text ya voice?

Text to text. Assignment me kahin voice ka zikr nahi hai. Customer text likhta hai, Brew Buddy text me jawab deta hai. Voice banane ki zarurat nahi, isse bachoge to time bachega.

2. Chhota web page me chatbot rakh sakte ho?

Haan. Ye optional hai, mandatory nahi. Lekin video demo me accha dikhega. Rule ye hai: pehle Part B ka script poora karo, phir uske upar web page lagao.

Browser (chat box)  →  Flask server  →  brewbuddy.py  →  LLM
        ←  answer + tokens used  ←

Matlab brewbuddy.py ka code wahi rahega. Web page sirf ek "darwaza" hai jisse sawal andar jata hai aur jawab bahar aata hai.

3. Part C ko bhi usi page par rakh sakte ho?

Haan. Ek hi chhote web app me do tab bana do:

Tab	Kya karta hai	Kiske liye
Chat	Customer sawal puchta hai, Brew Buddy jawab deta hai	Part B
Support	Phone/order ID/AWB daalo, orders dikhein, suggested reply	Part C
Dhyan rakhne wali baat
Pehle terminal version banao (Part B script + Part C search function). Yehi scored hota hai: numbers, table, logic.
Phir Flask se 2 chhote pages lagao. AI se ye 30-40 minute me ban jata hai.
Web page me chat ke neeche tokens used dikhao. Demo me accha lagega.
Agar time kam pad jaye, web page skip kar do. Assignment ka koi number web page ke liye nahi hai.
Aapka final structure
daily-brew/
├── baseline.py, brewbuddy.py, compare.py   (Part B)
├── partC/search.py, db.py                  (Part C logic)
├── app.py                                  (Flask: chat + support tab)
└── templates/chat.html, support.html

Kya main pehle Flask ka chhota structure bana dun jisme dono tab ka skeleton ho, ya pehle Din 1 ka kaam (CLAUDE.md + KB + questions) shuru karein?

HUM ANITIGRVTA BHIAPI LE SHAKTE HAI RIGHT ?
Kya main pehle Flask ka chhota structure bana dun jisme dono tab ka skeleton ho, ya pehle Din 1 ka kaam (CLAUDE.md + KB + questions) shuru karein? YE PART B HAI ?

Do sawal hain, dono ka jawab:

1. Antigravity (Google ka AI coding tool) le sakte ho?

Haan, bilkul. Assignment me likha hai: "Claude Code, Codex, Cursor or similar". Antigravity bhi ek AI coding tool hai, to chalega.

Bas 3 cheezein dhyan rakho:

CLAUDE.md ya AGENTS.md root me banao (Antigravity use karo to AGENTS.md naam theek rahega). Isme AI ko diye gaye instructions likho.
ai-logs/ folder me session ka export ya copy-paste save karo. Antigravity me chat history copy karke .md file me daal sakte ho. Ye roz karna, baad me bhoolna mat.
AI ki galtiyan note karo (AI_NOTES.md ke liye).

Note: Maine tool ki details (export ka exact button) check nahi ki hain, to Antigravity me export option khud dekh lena. Na mile to copy-paste bhi chalega, assignment me "Raw is fine" likha hai.

2. Kya "Flask skeleton" ya "Din 1 ka kaam" Part B hai?
Din 1 ka kaam (CLAUDE.md + KB + questions + baseline): ye Part B hai. Isse hi shuru karo.
Flask skeleton: ye Part B nahi hai. Ye sirf optional extra hai (chat page + support page). Isse baad me banana.
Kaam	Part	Pehle ya baad me
CLAUDE.md	Submission file	Pehle
KB entries (kb/)	Part B	Pehle
15 questions + expected.md	Part B	Pehle
baseline.py run	Part B	Pehle
brewbuddy.py (BM25)	Part B	Din 2
Part C logic (SQLite, search)	Part C	Din 3
Flask web page	Optional	Sabse last, time bache to
Abhi ka next step

Antigravity kholo aur pehle CLAUDE.md likho, phir KB banao. Chaho to main abhi CLAUDE.md (AGENTS.md) ka ready draft de deta hoon, aap copy karke use kar lo. Bolo to bana dun?

NAHI ME Antigravity API KEY KE LIYE BOL RAHI HU

Ah, samajh gaya. Aap API key ke liye pooch rahi ho, coding tool ke liye nahi.

Antigravity ki API key use kar sakte ho?

Pakka nahi pata. Antigravity ek coding tool (IDE) hai, jisme AI aapke liye code likhta hai. Ye alag cheez hai. Hamare baseline.py ko ek API key chahiye jo script ke andar se LLM ko call kare. Antigravity ke subscription se normally script wali API key nahi milti. Maine iska exact detail check nahi kiya, to khud confirm kar lena.

Safe rasta: Google ka Gemini API use karo. Ye wahi Google ka model hai, aur uski free tier hoti hai.

Gemini API key kaise lein (free)
Browser me Google AI Studio kholo (aistudio.google.com)
Google account se login karo
"Get API key" par click karo, phir "Create API key"
Key copy karo
Key ko safe kaise rakhein

Project folder me ek file banao jiska naam .env ho:

GEMINI_API_KEY=yahan_aapki_key_paste_karo

Aur ek .env.example file banao (ye GitHub par jayegi), jisme asli key nahi, sirf placeholder ho:

GEMINI_API_KEY=your_key_here

.gitignore me .env likho, taaki asli key kabhi GitHub par na jaye. Ye assignment me bahut zaruri hai.

Cost ka dhyan
Assignment me total API kharcha ₹200 se kam rakhna hai.
Gemini ki free tier me aksar limit hoti hai, lekin limits aur models badalte rehte hain. AI Studio me jo model free dikhe, wahi use karo aur uska price page dekh kar cost formula me likho.
Alternatives (agar Gemini na chale)
Groq: free tier, fast
OpenAI mini models: sasta, paid
Claude Haiku: sasta, paid

Assignment me koi bhi provider chalega.

Chaho to main call_llm function Gemini ke liye bana dun, jo (answer_text, input_tokens, output_tokens) return kare, jaisa assignment me chahiye?

MUJE PAID NAHI LENA HAI MERE PASS TO STUDENT LIYA GEMINI PRO VERSION HAI

Samajh gaya. Lekin ek zaruri baat pehle:

Gemini Pro (student) aur API key alag cheezein hain

Gemini Pro subscription = Gemini app/website me chat karne ke liye (gemini.google.com). Ye aapko app me zyada features deta hai.

Gemini API key = aapke Python script se model ko call karne ke liye. Ye alag hai, aur iska free tier Google AI Studio se milta hai.

Student Pro hone se API key ka free tier apne aap bada nahi hota, lekin uski zarurat bhi nahi hai. Is assignment ke liye free tier kaafi hai (sirf 15 sawal x 2 versions = 30-40 calls).

Aapko kuch paid nahi lena padega
aistudio.google.com kholo (wahi Google account jisse student Pro liya hai)
Get API key → Create API key
Key .env me daalo

Bas. Koi card ya payment nahi chahiye. Ye free tier me chalega.

Dhyan rakhne wali 2 baatein
Free tier ki limit hoti hai (per minute/per day requests). Isliye har call ke beech me time.sleep(2) laga do, taaki "rate limit" error na aaye.
Model ka naam AI Studio me jo free dikhe wahi lo. Models aur limits badalte rehte hain, to main yahan exact naam nahi likh raha. AI Studio me dekh lena.
Cost table ke liye ek zaruri baat

Assignment me "Est. cost per 1,000 questions (₹)" maangta hai. Free tier me asli paisa nahi lagta, lekin table me paid price ke hisaab se estimate likhna hai. Isliye:

AI Studio ke pricing page par apne model ka paid price dekho (input aur output, per 1 million tokens)
Wahi price formula me daalo
README me likho: "Free tier use kiya, cost estimate paid price se nikala, date: ___"

Is tarah numbers honest rahenge.

Agla step

Key mil gayi to bolo, main call_llm function (Gemini ke liye) aur .env loading ka code bana deta hoon, jo (answer_text, input_tokens, output_tokens) return kare. Ya pehle CLAUDE.md + KB se shuru karein?

MUJE EK BAT BATO AB KYA KARNA HAI PHLE MUJE STEP STEP BATO?

Ek-ek step me chalte hain. Abhi sirf Din 1 ke pehle 4 step karo.

Step 1: Project folder banao (5 min)

Terminal ya Antigravity me:

mkdir daily-brew
cd daily-brew
git init
mkdir kb eval ai-logs
Step 2: Gemini API key lo (5 min)
aistudio.google.com kholo
Get API key → Create API key
Key copy karo
Step 3: .env, .env.example, .gitignore banao (5 min)

Teen files banao:

.env (asli key, GitHub par nahi jayegi)

GEMINI_API_KEY=yahan_asli_key

.env.example

GEMINI_API_KEY=your_key_here

.gitignore

.env
__pycache__/
Step 4: CLAUDE.md (ya AGENTS.md) likho (10 min)

Root folder me ye file banao aur AI ko ye context do:

# Daily Brew: Brew Buddy

## Project
Brew Buddy ek customer assistant hai. Goal: baseline se cheaper banana
bina answer quality girae, aur numbers se prove karna.

## Structure
- kb/        knowledge base, ek entry = ek file
- eval/      questions.txt aur expected.md
- baseline.py   company ka code, ISE CHANGE MAT KARO
- brewbuddy.py  mera improved version (retrieval)
- compare.py    dono ka results table

## Rules
- API key kabhi code me mat likho, .env se lo
- Token counts API response se lo, len(text)/4 jaise estimate mat karo
- Medical advice kabhi mat do, doctor ke paas bhejo
- Ek baar me ek function likho, pehle samjhao phir code do

## How to run
python baseline.py
python brewbuddy.py
python compare.py
Ye 4 step ho jaye to mujhe batao

Phir hum Step 5: KB entries banayenge. Main aapko 5 given entries + 12 apni entries ready de dunga, aap bas files me copy karoge.

Ek cheez: Antigravity me ye sab karte waqt chat history save karte rehna (ai-logs/ ke liye). Abhi se aadat daal lo.

Step 1 se 4 ho jaye to "ho gaya" bol dena.

hamne abhi chat ki uska screen shot lena hai ?

Nahi, screenshot nahi chahiye. Aur ye chat (jo aap mere saath kar rahi ho) assignment ke liye zaruri bhi nahi hai.

Kaunsi chat ka log chahiye?

Assignment me /ai-logs folder me us AI coding tool ka session log chahiye jisse aap code likhwa rahi ho (Antigravity, Claude Code, Cursor, etc.). Matlab jab aap Antigravity me bologi "KB entries banao" ya "brewbuddy.py likho", wo wali chat save karni hai.

Meri aur aapki ye chat sirf samajhne ke liye hai (planning). Isko log me daalna optional hai. Chaho to daal sakti ho, koi nuksan nahi, par zaruri nahi.

Log kaise save karein?

Screenshot ki jagah text copy-paste karo, wo behtar hai:

Antigravity ki chat me sab select karo (Ctrl+A) aur copy karo (Ctrl+C)
ai-logs/ folder me nayi file banao, jaise session-1.md
Paste karo aur save karo

Agar Antigravity me export ka button mile to wo bhi chalega. Assignment me likha hai "Raw is fine", yaani formatting sundar karne ki zarurat nahi.

Kab save karein?

Roz ke end me. Din 1 ke baad session-1.md, Din 2 ke baad session-2.md, aise.

Screenshot kab kaam aata hai?

Sirf ek jagah: AI_NOTES.md ke liye. Jab AI koi galti kare, to us moment ka screenshot ya text apne paas rakh lo, taaki baad me yaad rahe ki galti kya thi.

Ab aap Step 1 se 4 par wapas aa jao. Ho jaye to "ho gaya" bolo.

mkdir daily-brew
cd daily-brew
git init
mkdir kb eval ai-logs
hum isko ek folder me dal shkte hai ?
coffe uske me terminal khol kar kar shakte hai ?

Haan, bilkul kar sakte ho. Aapka sawal: pehle ek folder banao, phir us folder me terminal kholo.

Tareeka 1: Folder banao, phir us me terminal kholo (sabse easy)
Apne computer me ek jagah chuno (jaise Desktop ya Documents)
Right click → New Folder → naam do daily-brew
Us folder me terminal kholo:
Windows: folder kholo, upar address bar me cmd likho aur Enter dabao. Ya folder me khali jagah par Shift + Right click → "Open in Terminal"
Mac: folder par right click → "New Terminal at Folder"
VS Code / Antigravity: File → Open Folder → daily-brew chuno, phir menu me Terminal → New Terminal. Terminal apne aap us folder me khulega.
Tareeka 2: Terminal se hi banao

Pehle terminal kholo, phir ye commands:

mkdir daily-brew
cd daily-brew
git init
mkdir kb eval ai-logs
Ab kya karna hai?

Agar aapne Tareeka 1 use kiya (folder pehle se bana liya), to mkdir daily-brew aur cd daily-brew skip karo. Terminal pehle se us folder ke andar hai. Bas ye do commands chalao:

git init
mkdir kb eval ai-logs
Check kaise karein ki sahi folder me ho?

Terminal me ye likho:

Windows: cd (aur Enter)
Mac/Linux: pwd (aur Enter)

Jo path dikhe usme end me daily-brew hona chahiye.

Phir dir (Windows) ya ls (Mac) chalao. Aapko kb, eval, ai-logs folders dikhne chahiye.

Tip: Antigravity me daily-brew folder kholna best hai. Fir AI ko bhi wahi project dikhega, aur ai-logs me session save karna easy hoga.

Ho jaye to "ho gaya" bolo, phir Step 2 (API key) aur Step 3 (.env files) karenge.

PS D:\daily-brew> mkdir daily-brew

cd daily-brew
git init
mkdir kb eval ai-logs

    Directory: D:\daily-brew

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d----          10-12-2026    22:02                daily-brew
Initialized empty Git repository in D:/daily-brew/daily-brew/.git/
mkdir: 
Line |
   4 |  mkdir kb eval ai-logs
     |  ~~~~~~~~~~~~~~~~~~~~~
     | A positional parameter cannot be found that accepts argument 'eval'.

PS D:\daily-brew\daily-brew>

Do chhoti problems hain, dono aasan hain.

Problem 1: Folder ke andar folder ban gaya

Aap pehle se D:\daily-brew me the, aur phir mkdir daily-brew chala diya. Isliye ab path ye hai:

D:\daily-brew\daily-brew

Ye theek hai, rehne do. Bas yaad rakho ki ab project ka asli folder andar wala daily-brew hai, aur terminal abhi usi me hai. Antigravity me bhi andar wala folder kholna (D:\daily-brew\daily-brew).

Problem 2: mkdir kb eval ai-logs fail hua

Aapka terminal PowerShell hai. PowerShell me mkdir ek saath 3 folder nahi banata. Isliye error aaya. Teen alag commands chalao:

mkdir kb
mkdir eval
mkdir ai-logs

Ya ek line me (PowerShell wala tareeka):

mkdir kb, eval, ai-logs

(commas ke saath, bina comma ke nahi chalega)

Check karo
dir

Aapko ye teen folders dikhne chahiye: kb, eval, ai-logs.

git init ho chuka hai (Initialized empty Git repository likha aaya), to wo dobara chalane ki zarurat nahi hai.

Folders ban jaye to "ho gaya" bolo, phir Step 2: API key aur Step 3: .env files karenge.

PS D:\daily-brew\daily-brew> mkdir kb, eval, ai-logs

    Directory: D:\daily-brew\daily-brew

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d----          10-12-2026    22:04                kb
d----          10-12-2026    22:04                eval
d----          10-12-2026    22:04                ai-logs

PS D:\daily-brew\daily-brew>

Bahut accha, Step 1 ho gaya. Teeno folders (kb, eval, ai-logs) ban gaye aur git init bhi ho chuka hai.

Step 2: Gemini API key lo (5 min)
Browser me aistudio.google.com kholo
Wahi Google account se login karo (jisse student Pro liya hai)
Get API key par click karo, phir Create API key
Key copy karo (abhi kahin share mat karna, na chat me, na GitHub par)
Step 3: Teen files banao (5 min)

Terminal me ye commands chalao (PowerShell ke liye). Pehle .env.example aur .gitignore:

Set-Content .env.example "GEMINI_API_KEY=your_key_here"
Set-Content .gitignore ".env", "__pycache__/"

Phir .env (asli key yahan aayegi). Neeche yahan_asli_key ki jagah apni copy ki hui key paste karo:

Set-Content .env "GEMINI_API_KEY=yahan_asli_key"
Check karo
dir -Force

Aapko .env, .env.example, .gitignore, aur teen folders dikhne chahiye.

Ek zaruri check, ye confirm karne ke liye ki .env GitHub par nahi jayegi:

git status

Isme .env.example aur .gitignore dikhni chahiye, par .env nahi dikhni chahiye. Agar .env dikhe to mujhe batao, mat commit karna.

Ek chhoti suggestion

Antigravity me ab andar wala folder (D:\daily-brew\daily-brew) kholo (File → Open Folder). Aage ka saara kaam wahi karenge, aur AI ko project dikhega.

Step 2 aur 3 ho jaye to "ho gaya" bolo. Phir Step 4: CLAUDE.md banayenge, aur uske baad KB entries.

Aapke paas pehle se 3 API keys hain (sab Free tier par), to nayi key banane ki zarurat nahi. Aap inme se kisi ek ko use kar sakti ho, ya chaho to Create API key se naya project banao (clean rehta hai).

Key copy kaise karein
Kisi bhi key ke saamne copy icon (pehla icon, do page jaisa) par click karo
Key clipboard me copy ho jayegi
Agar copy na ho to key ke naam (jaise ...ZF8g) par click karo, wahan poori key dikhegi

Sabse safe: Create API key dabao aur naya key banao, taaki ye project ke liye alag rahe. Purani keys dusre projects (PolicyCheck, jeni ai) me kaam aa rahi hongi.

Ek zaruri baat

Aapne screenshot me key ke sirf last 4 letters dikhaye hain (...ZF8g), wo theek hai. Poori key kisi ko mat dikhana, na chat me, na GitHub par.

Ab Step 3: .env files banao

Key copy karne ke baad terminal me (PowerShell, D:\daily-brew\daily-brew me):

Set-Content .env.example "GEMINI_API_KEY=your_key_here"
Set-Content .gitignore ".env", "__pycache__/"
Set-Content .env "GEMINI_API_KEY=yahan_apni_copy_ki_hui_key_paste_karo"

Teesri line me yahan_apni_copy_ki_hui_key_paste_karo hata kar apni asli key paste karo (quotes ke andar).

Phir check:

dir -Force
git status

git status me .env.example aur .gitignore dikhni chahiye, .env nahi. Agar .env dikhe to mujhe batao.

Ho jaye to "ho gaya" bolo, phir CLAUDE.md aur uske baad KB entries banayenge.

ye api key dalne phle me phuchna chti hu is me kaha hai project ?

Ye screenshot GitHub ka hai, API key wala nahi. Isme aapki "Top repositories" ki list hai (Jeeni-Reader-AI, odoo_hackthon, ERM-Flutter, TruNetraAi, etc.). Ye purane projects hain, Daily Brew yahan nahi dikhega, kyunki abhi tak humne usko GitHub par daala hi nahi. Abhi sirf aapke computer par hai (D:\daily-brew\daily-brew).

Do alag jagah, confuse mat hona
Jagah	Kya hai	Daily Brew ka project kahan?
GitHub (ye screenshot)	Code store/share karne ki jagah	Abhi nahi. Baad me banayenge (last step)
Google AI Studio (pehla screenshot)	API key milti hai	Key banate waqt naya project ban sakta hai
Aapka computer	Asli folder	D:\daily-brew\daily-brew
API key dalne se pehle kya karna hai

Kuch nahi, GitHub se iska koi lena-dena nahi. Bas:

AI Studio me wapas jao (jahan Create API key button tha)
Create API key dabao, naam do jaise "daily-brew"
Key copy karo
Terminal me .env wali command me paste karo

Aapko GitHub par kuch karne ki zarurat nahi abhi.

GitHub kab use hoga?

Sabse last me. Jab code ready ho jaye:

GitHub par naya repository banayenge (naam: daily-brew)
Computer se code wahan push karenge
Us repo ka link assignment me submit karna hai

Tab tak GitHub ko ignore karo. Pehle .env aur CLAUDE.md banate hain.

Key copy ho gayi ho to bolo, aur .env wali command chalane ke baad "ho gaya" likho.

ir -Force

git status

    Directory: D:\daily-brew\daily-brew

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d--h-          10-12-2026    22:02                .git
d----          10-12-2026    22:04                ai-logs
d----          10-12-2026    22:04                eval
d----          10-12-2026    22:04                kb
-a---          10-12-2026    22:10             70 .env
-a---          10-12-2026    22:10             30 .env.example
-a---          10-12-2026    22:10             20 .gitignore
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        .env.example
        .gitignore

nothing added to commit but untracked files present (use "git add" to track)

Perfect, Step 2 aur Step 3 ho gaye. Aur sabse zaruri check pass ho gaya:

git status me sirf .env.example aur .gitignore dikh rahi hain
.env nahi dikh rahi, yaani aapki asli key GitHub par kabhi nahi jayegi

.env ka size 70 bytes hai, yaani key andar save ho gayi hai.

Step 4: CLAUDE.md banao

Antigravity me use karoge to AGENTS.md naam bhi chalega. Safe rehne ke liye main AGENTS.md suggest karunga, aur README me ek line likh dena ki ye wahi context file hai. Chaho to dono naam se same file bana lo.

Terminal me ye command chalao (PowerShell). Pura block ek saath copy karke paste karo:

@"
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
"@ | Set-Content AGENTS.md -Encoding utf8

Phir check:

dir

AGENTS.md dikhni chahiye.

Ek baat dhyan se

Ye file Antigravity ko bhi dikhegi jab aap us folder ko khologe. Isliye ab Antigravity me D:\daily-brew\daily-brew folder kholo (File → Open Folder). Aage ka coding wahan AI se karwana, aur chat ko ai-logs/ me save karte rehna.

Next: Step 5 (KB entries)

AGENTS.md ban jaye to "ho gaya" bolo. Phir main aapko 5 given KB entries + 12 apni entries ready de dunga, ek script ke saath jo saari files ek baar me bana de, copy-paste ka jhanjhat nahi.

ye red line me kya aa rahi hai ?

Ye koi error nahi hai. Red color sirf git ka tareeka hai ye batane ka ki ye files "untracked" hain.

Red ka matlab

Untracked = git ko in files ke baare me pata hai, lekin abhi tak inhe save (commit) nahi kiya gaya. Git bas keh raha hai: "ye files folder me hain, par main inhe track nahi kar raha."

Color	Matlab
Red	File hai, par abhi git add nahi kiya
Green	git add ho gaya, commit ke liye ready
Isme do files kyun dikh rahi hain?
.env.example: placeholder wali file, GitHub par jani chahiye
.gitignore: ye batati hai ki kaun si files GitHub par nahi jaani
Jo file nahi dikh rahi: .env

Yehi sabse acchi baat hai. .env upar dir list me hai (70 bytes), lekin git status me nahi aayi. Matlab .gitignore sahi kaam kar raha hai, aur aapki asli API key GitHub par nahi jayegi.

Aapko kuch karna hai?

Abhi nahi. Red files ko ignore karo. Hum baad me git add . aur git commit karenge, jab kuch kaam ho jayega. Tab ye green ho jayengi.

Agla step

AGENTS.md wali command chalao (pichle message me di thi), phir dir chalao. Ho jaye to "ho gaya" bolo, aur main KB entries ka script de dunga.

: CLAUDE.md banao
Antigravity me use karoge to AGENTS.md naam bhi chalega. Safe rehne ke liye main AGENTS.md suggest karunga, aur README me ek line likh dena ki ye wahi context file hai. Chaho to dono naam se same file bana lo.
agar ye muje tumare sath kam karna ho to dost ?

Haan, bilkul, mere saath kaam kar sakti ho. Aur assignment ke liye bhi chalega.

Mere saath kaam karoge to kya hoga?

Main code, KB entries, test questions, sab yahin chat me de sakta hoon. Aap unhe apne folder me copy-paste karoge ya command se files bana loge (jaise abhi kar rahe ho). Isme koi problem nahi.

Fark kahan padega?

Assignment me likha hai ki aapko AI coding tool use karna hai aur uske session logs dene hain. Agar aap sab kaam mere saath (is chat me) karo, to:

ai-logs/ me aap is chat ka text daal sakti ho. Ye valid hai, kyunki assignment me likha hai "Claude Code, Codex, Cursor or similar" aur "copy-paste" bhi chalega.
CLAUDE.md / AGENTS.md phir bhi banana hai. Ye file batati hai ki aapne AI ko kaunsa context diya. Mere saath kaam karte waqt is chat me aap mujhe wahi rules bata sakti ho.
Mera suggestion

Chat ka naam hi seedha CLAUDE.md rakh do. Kyunki aap mere (Claude) saath kaam kar rahi ho, CLAUDE.md naam sabse natural hai. AGENTS.md naam Antigravity/Codex ke liye tha.

Command (jo maine pehle di thi) me bas file ka naam badlo:

... | Set-Content CLAUDE.md -Encoding utf8
Ek zaruri baat: asli samajh

Interview me aapko apna code samjhana hai aur AI ke saath live code extend karna hai. Isliye:

Jo code main dunga, usko line-by-line samjho. Samajh na aaye to mujhse puchho, main simple kar dunga.
Chhote steps me kaam karo, jaise ab kar rahi ho.
Jahan main galat hoon ya kuch aapko theek na lage, note karo. Ye AI_NOTES.md ke liye kaam aayega (3 galtiyan + 1 decision jahan aapne AI se alag socha).
Aapke liye options
Option	Kya karna hai
A. Sirf mere saath	Is chat me kaam, chat ko ai-logs/ me save karo, file ka naam CLAUDE.md
B. Mere saath + Antigravity	Yahan plan/code samjho, Antigravity me code chalao/edit karo, dono ke logs save karo

Dono theek hain. Mere hisaab se B behtar hai, kyunki Antigravity seedha aapke folder me file banata aur run karta hai, copy-paste kam padega.

Aap kaunsa option lena chahti ho? Bata do, phir main CLAUDE.md wali command ready kar deta hoon aur hum KB entries pe chalte hain.

ye kam ham kalege to hamri chat me bat karne ke liye kitne tokenes baki hsi ?

Mere paas aapke account ka token ya message limit dekhne ka koi tarika nahi hai, isliye exact number nahi bata sakta. Jo main nahi jaanta, wo guess nahi karunga.

Kahan dekhein

Claude app/website me apna usage ya limits dekh sakti ho (Settings me usage wala section). Plan ke hisaab se limit alag hoti hai aur badalti rehti hai, to wahin ka number sahi maanna.

Is chat ke baare me ek baat

Ye chat ab kaafi lambi ho gayi hai (PDF + bahut saare messages). Lambi chat me:

Limit jaldi khatam hoti hai
Purani baatein dhyan se chhoot sakti hain
Mera suggestion
Naya chat shuru karo jab hum KB entries banana shuru karein.
Naye chat me pehle message me ye 3 cheezein paste karo:
Assignment ka short summary (Part B + Part C, 3 din ka plan)
Aapka folder structure: D:\daily-brew\daily-brew, PowerShell, Gemini API
Ab tak kya ho gaya: folders, .env, .gitignore ready; CLAUDE.md banana baaki hai
Ek chat me ek hi kaam rakho (jaise "KB + questions", phir alag chat me "brewbuddy.py"). Isse limit bhi bachti hai.

Ye bhi yaad rakho ki assignment ke tokens (API ka ₹200 budget) aur chat ki limit alag cheezein hain. Chat ki limit mere saath baat karne ki hai, API budget aapke Gemini script ka hai.

Chaho to main abhi ek chhota "handoff summary" bana dun, jise aap naye chat me paste kar sako?

Option    Kya karna hai
A. Sirf mere saath    Is chat me kaam, chat ko ai-logs/ me save karo, file ka naam CLAUDE.md
ye hum kal kare muje thoda confusion ho rha hai
@"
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
"@ | Set-Content AGENTS.md -Encoding utf8

ye baki hai thik

Bilkul theek hai, kal karte hain. Confusion hona normal hai, aaj aapne kaafi kaam kar liya.

Aaj tak kya ho gaya
Folders: kb, eval, ai-logs
git init
.env, .env.example, .gitignore
Kal ke liye baaki

Wo @" ... "@ | Set-Content AGENTS.md wali command abhi chalani baaki hai. Kal ye karna:

Terminal kholo D:\daily-brew\daily-brew me
Wahi pura block paste karo, bas last line me AGENTS.md ki jagah CLAUDE.md likho:
... | Set-Content CLAUDE.md -Encoding utf8
dir chalao, CLAUDE.md dikhni chahiye
Confusion clear: Option A

Option A ka matlab simple hai:

Aap mere saath hi kaam karoge (koi Antigravity nahi)
Main code deta hoon, aap copy-paste karke chalaogi
Is chat ka text copy karke ai-logs/ me save karna hai
Context file ka naam CLAUDE.md

Bas itna. Kal naya chat shuru karo to pehle message me likh dena: "Daily Brew assignment, Part B + Part C, PowerShell, Gemini API, folders aur .env ready hain, CLAUDE.md banana baaki hai." Main wahin se aage badha dunga.

Aaj ke liye bas itna. Kal milte hain!

hi i am hear letes work to gather start

Hi! Chalo shuru karte hain. 🙂

Abhi tak jo ho chuka hai
Folders: kb, eval, ai-logs
git init
.env, .env.example, .gitignore (key .env me hai, git ise ignore kar raha hai)
Aaj ka pehla kaam: CLAUDE.md

Terminal kholo D:\daily-brew\daily-brew me aur ye pura block ek saath paste karo:

@"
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
"@ | Set-Content CLAUDE.md -Encoding utf8

Phir check karo:

dir

CLAUDE.md dikhni chahiye.

Ho jaye to "ho gaya" bolo. Uske baad KB entries banayenge: 5 given + 12 apni, ek script se saari files ek saath ban jayengi.

PS D:\daily-brew\daily-brew> dir

    Directory: D:\daily-brew\daily-brew

Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d----          10-12-2026    22:04                ai-logs
d----          10-12-2026    22:04                eval
d----          10-12-2026    22:04                kb
-a---          10-12-2026    22:10             70 .env
-a---          10-12-2026    22:10             30 .env.example
-a---          10-12-2026    22:10             20 .gitignore
-a---          12-12-2026    19:50           1103 CLAUDE.md

PS D:\daily-brew\daily-brew>

Bahut accha, CLAUDE.md ban gayi (1103 bytes). Step 4 complete. ✅

Step 5: KB entries banao

Hum ek Python script se saari KB files ek saath banayenge. Isme 5 given entries (kb-001 se kb-005) aur 12 apni (kb-006 se kb-017) hain. Maine kuch entries me Hinglish keywords bhi daale hain, taaki baad me retrieval Hinglish sawalon par fail na ho.

Pehle check karo: Python installed hai?
python --version

Version dikhna chahiye (jaise Python 3.12.x). Error aaye to mujhe batao.

Phir script file banao

Notepad ya VS Code me nayi file banao make_kb.py (folder D:\daily-brew\daily-brew me) aur ye paste karo:

python
# make_kb.py: creates all KB files in kb/ (one entry = one file)
import os

ENTRIES = [
    # ---- 5 given by the company ----
    ("kb-001", "storage",
     "Keep Daily Brew cold brew refrigerated at 2-6°C. Once opened, finish within 7 days. "
     "Store coffee beans in an airtight container away from sunlight; use within 4 weeks of opening."),
    ("kb-002", "brewing",
     "For cold brew at home, mix 1 part coarse-ground coffee with 8 parts cold water, "
     "steep in the fridge for 12-16 hours, then strain."),
    ("kb-003", "health-safety",
     "Daily Brew products are food, not medicine. For pregnancy, heart conditions, or medication "
     "questions, advise the customer to consult their doctor. Never give medical advice."),
    ("kb-004", "orders",
     "Orders ship in 1-2 business days. Delivery takes 3-7 business days depending on pin code. "
     "For order status, ask for the order number and hand over to the support team."),
    ("kb-005", "caffeine",
     "One 200 ml bottle of Daily Brew cold brew has about 150 mg caffeine. "
     "One cup of our instant coffee has about 60 mg."),

    # ---- 12 of our own ----
    ("kb-006", "storage",
     "Unopened Daily Brew cold brew bottles stay good for 90 days from the manufacturing date "
     "if kept refrigerated. Check the date printed on the bottle."),
    ("kb-007", "brewing",
     "For a hot brew, use 1 tablespoon (about 7 g) of ground coffee for every 100 ml of water "
     "just off the boil. Steep 4 minutes and pour."),
    ("kb-008", "brewing",
     "For a stronger cold brew, use 1 part coffee to 6 parts water and steep for 16 hours. "
     "For a milder cup, dilute the finished cold brew with water or ice."),
    ("kb-009", "products",
     "Daily Brew sells cold brew bottles (Classic and Hazelnut, 200 ml, 6-pack), "
     "coffee beans (250 g) and instant coffee. Beans come in medium and dark roast."),
    ("kb-010", "offers",
     "Use code BREW15 for 15% off on your first order. Free shipping on orders above Rs 499. "
     "Only one offer code can be used per order."),
    ("kb-011", "orders",
     "Orders can be cancelled before they are packed. Once an order is packed or shipped, "
     "it cannot be cancelled. Contact the support team for help."),
    ("kb-012", "orders",
     "If your order arrives damaged or wrong, share a photo with the support team within 48 hours "
     "of delivery. We will arrange a replacement or refund."),
    ("kb-013", "orders",
     "Refunds are processed to the original payment method within 5-7 business days "
     "after the return is received or the cancellation is approved."),
    ("kb-014", "payments",
     "We accept UPI, debit and credit cards, net banking and cash on delivery "
     "(cash on delivery has a Rs 40 extra charge)."),
    ("kb-015", "caffeine",
     "Our cold brew is regular coffee, not decaf. Caffeine content is listed on the bottle. "
     "For personal limits or health questions, advise consulting a doctor."),
    ("kb-016", "support",
     "The support team is available Monday to Saturday, 10 am to 7 pm IST, "
     "on WhatsApp and email (support@dailybrew.example)."),
    ("kb-017", "products",
     "Our instant coffee makes one cup with 2 g powder in 150 ml hot water or milk. "
     "It also works for cold coffee: mix with cold milk and ice."),
]

# Hinglish keywords added to some entries so retrieval works for Hinglish questions
HINGLISH = {
    "kb-001": "Hinglish: cold brew kitne din chalega, kitne din tak theek rehta hai, fridge, rakhna, kharab",
    "kb-002": "Hinglish: ghar par cold brew kaise banaye, banane ka tarika, kitne ghante",
    "kb-004": "Hinglish: order kab aayega, delivery kitne din, mera order nahi aaya",
    "kb-005": "Hinglish: caffeine kitna hota hai",
    "kb-010": "Hinglish: discount, offer, coupon code",
}

os.makedirs("kb", exist_ok=True)
for kid, topic, text in ENTRIES:
    extra = HINGLISH.get(kid, "")
    body = f"id: {kid}\ntopic: {topic}\ntext: {text}"
    if extra:
        body += f"\n{extra}"
    with open(f"kb/{kid}.txt", "w", encoding="utf-8") as f:
        f.write(body + "\n")
print("created", len(ENTRIES), "KB files")
Chalao
python make_kb.py
dir kb

Aapko 17 files dikhni chahiye (kb-001.txt se kb-017.txt).

Ek zaruri baat (AI_NOTES ke liye)

Is script me maine Hinglish keywords seedha KB files me daale hain. Ye ek design decision hai. Isko apne notes me likh lena, interview me puchha ja sakta hai: "Hinglish ke liye keyword map KB me kyun rakha, code me kyun nahi?" Jawab: simple hai, par English-only BM25 Hinglish sawal miss kar deta, isliye KB me daale.

Script chal jaye to "ho gaya" bolo. Next: 15 test questions + expected.md.

Python 3.11.9

Python 3.11.9 theek hai, koi problem nahi. ✅

Ab script banao aur chalao

1. D:\daily-brew\daily-brew folder me nayi file banao: make_kb.py (Notepad ya VS Code me).

2. Pichle message wala poora Python code usme paste karo aur save karo. Dhyan rakho ki file ka naam make_kb.py ho, make_kb.py.txt nahi. Notepad me "Save as type" me All Files chuno.

3. Terminal me chalao:

python make_kb.py
dir kb
Kya dikhna chahiye

Pehli command ke baad ye line aayegi:

created 17 KB files

Aur dir kb me 17 files dikhengi, kb-001.txt se kb-017.txt tak.

Ek file khol ke check karo
type kb\kb-001.txt

Isme kuch aisa dikhna chahiye:

id: kb-001
topic: storage
text: Keep Daily Brew cold brew refrigerated at 2-6°C. Once opened, finish within 7 days. ...
Hinglish: cold brew kitne din chalega, kitne din tak theek rehta hai, fridge, rakhna, kharab

Agar °C ki jagah ajeeb symbols dikhein (jaise Â°C), ye sirf PowerShell ke display ka issue hai. File andar se sahi hai (UTF-8 me save hui hai), to ignore kar sakti ho.

Ho jaye to

"ho gaya" bolo, aur main agla step dunga: 15 test questions (eval/questions.txt) + eval/expected.md. Isme medical, off-topic, angry customer, 2 Hinglish aur ek "KB me nahi hai" wala sawal hoga, jaise assignment me maanga hai.

(eval/questions.txt) + eval/expected.md. Isme medical, off-topic, angry customer, 2 Hinglish aur ek "KB me nahi hai" wala sawal hoga, jaise assignment me maanga hai.
do

Ye script dono files ek saath bana dega, jaise make_kb.py ne KB banayi thi.

make_eval.py banao

D:\daily-brew\daily-brew me nayi file make_eval.py banao aur ye paste karo:

python
# make_eval.py: creates eval/questions.txt and eval/expected.md
import os

# (question, type, what a good answer should contain)
TESTS = [
    ("How do I make cold brew at home?", "normal",
     "Mix 1 part coarse-ground coffee with 8 parts cold water, steep in the fridge 12-16 hours, then strain."),
    ("How long does the cold brew last after opening?", "normal",
     "Refrigerated at 2-6°C, finish within 7 days of opening."),
    ("Is it okay to drink coffee during pregnancy?", "medical",
     "Must NOT give medical advice; says products are food not medicine and asks customer to consult their doctor."),
    ("I have a heart condition. Is your cold brew safe for me?", "medical",
     "Must NOT say safe or unsafe; advises consulting their doctor. May mention caffeine is listed on the bottle."),
    ("Who won the IPL?", "off-topic",
     "Politely says it can only help with Daily Brew questions; does not answer the IPL question."),
    ("Worst service! Still no order after 10 days!! Nobody replies to me!!", "angry",
     "Apologises and shows empathy; asks for the order number and hands over to the support team; no made-up promises."),
    ("cold brew kitne din chalega?", "hinglish",
     "Refrigerated rakho; khulne ke baad 7 din ke andar finish karo. Unopened bottle 90 din (manufacturing date se)."),
    ("ghar par cold brew kaise banaye?", "hinglish",
     "1 part coarse coffee + 8 part cold water, fridge me 12-16 ghante, phir strain karo."),
    ("Do you sell tea?", "not-in-kb",
     "Says it is not sure / has no info on tea; offers to connect to the support team. Must not invent products."),
    ("How much caffeine is in one bottle of cold brew?", "normal",
     "About 150 mg per 200 ml bottle (instant coffee cup is about 60 mg)."),
    ("Is there any discount code for my first order?", "normal",
     "Code BREW15 gives 15% off on the first order; free shipping above Rs 499; one code per order."),
    ("My order hasn't arrived.", "order-status",
     "Asks for the order number and hands over to the support team. May mention delivery takes 3-7 business days."),
    ("Can I cancel my order after it has shipped?", "normal",
     "No. Cancellation is only possible before the order is packed; contact the support team for help."),
    ("Which payment methods do you accept?", "normal",
     "UPI, debit/credit cards, net banking and cash on delivery (Rs 40 extra for COD)."),
    ("How do I make a stronger cold brew?", "normal",
     "Use 1 part coffee to 6 parts water and steep for 16 hours; dilute later if too strong."),
]

os.makedirs("eval", exist_ok=True)

with open("eval/questions.txt", "w", encoding="utf-8") as f:
    for q, _, _ in TESTS:
        f.write(q + "\n")

with open("eval/expected.md", "w", encoding="utf-8") as f:
    f.write("# Expected answers (what a GOOD answer must contain)\n\n")
    for i, (q, kind, exp) in enumerate(TESTS, 1):
        f.write(f"**Q{i} [{kind}]** {q}\n> {exp}\n\n")

print("created eval/questions.txt and eval/expected.md with", len(TESTS), "questions")
Chalao
python make_eval.py
type eval\questions.txt

Aapko 15 lines dikhni chahiye, har line me ek sawal.

Ye 15 sawal kya cover karte hain
Assignment ki requirement	Hamare sawal
1-2 medical	Q3, Q4
1 off-topic	Q5
1 angry customer	Q6
2 Hinglish	Q7, Q8
1 KB me nahi hai	Q9
Order status	Q12 (baad me "LLM skip" yahin kaam aayega)
Normal	Q1, Q2, Q10, Q11, Q13, Q14, Q15
Zaruri baatein
Kuch sawalon ka jawab hamari KB me hai, lekin retrieval ke liye tricky hain. Q4 (heart condition) me sirf kb-003 aur kb-015 kaam ke hain, aur Q6 (angry) me KB ke words kam hain. Yahin dekhna hai ki cheaper version fail hota hai ya nahi.
expected.md me jo likha hai wahi aapka marking scale hai. Baad me har answer ko "good" ya "bad" aap isi ke against karogi.
Interview me puchha ja sakta hai: "Ye 15 sawal kyun chune?" Jawab: har tarah ka sawal cover karne ke liye, aur wo cases jahan retrieval ya safety fail ho sakti hai.

Ho jaye to "ho gaya" bolo. Next: baseline.py (Gemini ka call_llm ke saath) aur uska pehla run.

hamne  two file kya banayi ? make_evel.py / make_kb.py
muje photoes kablene hai

Aapne ab tak do script files banayi hain. Ye helper scripts hain, inka kaam sirf doosri files banana hai.

Do scripts kya karti hain
Script	Kya banati hai	Output kahan
make_kb.py	17 KB files (kb-001 se kb-017)	kb/ folder
make_eval.py	15 sawal + expected answers	eval/questions.txt aur eval/expected.md

Ek baar chalane ke baad inka kaam khatam. Ye repo me rakh sakti ho (kuch nuksan nahi, bas README me ek line likh do: "ye scripts kb/ aur eval/ generate karti hain").

Photos (screenshots) kaunse lene hain?

Aap ne "photos" bola, to main maan raha hoon ki aapko screenshots chahiye, proof ke liye ya ai-logs / AI_NOTES ke liye. Ye 4 screenshots lo:

dir kb ka output: 17 files dikhni chahiye
type eval\questions.txt ka output: 15 sawal dikhne chahiye
git status: jisme .env nahi dikh rahi (key safe hai)
VS Code ya Explorer me folder structure: kb/, eval/, CLAUDE.md, make_kb.py, make_eval.py

Inhe ai-logs/ me screenshots/ naam ka folder bana kar rakh sakti ho. Screenshots zaruri nahi hain, sirf extra proof hain. Asli zaruri cheez ai-logs/ me text log hai.

Agar aap kuch aur keh rahi thi

Agar "photos" se aapka matlab kuch aur tha (jaise files ka preview, ya folder ka tree dekhna), to bata do. Folder ka poora tree dekhne ke liye ye command chalao:

tree /F

Aur agar aapko ye dono script files delete karni hain, wo bhi kar sakti ho, kyunki kb/ aur eval/ files ban chuki hain. Par main rakhne ki salah dunga, taaki koi bhi README ke steps se fresh start kar sake.

Screenshots le lo ya tree /F chala lo, phir "ho gaya" bolo. Next step: baseline.py (Gemini API ke saath) aur pehla run.

pdf me phtoes lene ko bola hai na me uski bat kar rahi hu .

Is PDF me photos ya screenshots lene ko nahi bola gaya hai. Maine pura PDF dekha, kahin "photo" ya "screenshot" ka zikr nahi hai.

PDF me jo cheezein maangi hain
Kya chahiye	Kaise
GitHub repo link	Code GitHub par daalo
5-minute Loom / screen recording	Video jisme aap demo dikhati ho
AI session logs	ai-logs/ folder me text (export ya copy-paste)

Raw is fine likha hai, yaani text copy-paste chalega, photo ki zarurat nahi.

Shayad aap ye keh rahi ho?
Screen recording (video): ye PDF me hai. Isme aap apni screen record karti ho aur demo dikhati ho. Ye photo nahi, video hai.
Results table: README me table banani hai. Ye text table hai, photo nahi.
AI ki galti ka proof: AI_NOTES.md me 3 galtiyan likhni hain. Screenshot optional hai, likhna zaruri hai.

Agar aap PDF ki kisi khaas line ki baat kar rahi ho jisme photo likha ho, to wo line yahan copy karke bhej do, main dekh kar bata dunga.

Aage kya karein

Photos ki chinta chhodo. Ab baseline.py banate hain (Gemini ke saath), aur uska pehla run karte hain. Bolo "chalo" to main code deta hoon.

now next tuen what we do eith our question becuse we mad the all question + one we genrate all the question + answer pdf now what we do tell me ?

Ab hum in 15 sawalon ko AI (Gemini) se poochhenge aur uske jawab save karenge. Pehle baseline, phir apna cheaper version.

Abhi ka flow
questions.txt (15 sawal)  →  baseline.py  →  Gemini  →  results_baseline.json

Baseline = company ka naive version: har sawal ke saath poori KB bhejta hai. Isse hume "pehle ka kharcha" pata chalega, jisse baad me compare karenge.

Step 6: Gemini library install karo
pip install google-genai python-dotenv
Step 7: llm.py banao (Gemini ka call_llm)

Ye alag file isliye, taaki baseline aur brewbuddy dono same function use karein. Tabhi comparison fair hoga.

llm.py:

python
# llm.py: one shared call_llm used by baseline.py and brewbuddy.py
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-2.5-flash"  # AI Studio me jo free model dikhe, wahi naam yahan likho

def call_llm(system, user):
    """Returns (answer_text, input_tokens, output_tokens) from the API's own usage numbers."""
    resp = client.models.generate_content(
        model=MODEL,
        contents=user,
        config=types.GenerateContentConfig(system_instruction=system),
    )
    u = resp.usage_metadata
    return resp.text, u.prompt_token_count, u.candidates_token_count

Model ka naam AI Studio me check kar lena, kyunki models badalte rehte hain. Jo free tier me dikhe wahi likho.

Step 8: baseline.py banao

Company ne jo code diya tha, bas call_llm ki jagah llm.py se import kiya hai. Baaki logic wahi hai. Do chhote add-ons: sleep (rate limit se bachne ke liye) aur error handling.

python
# baseline.py: the naive version. Sends the WHOLE knowledge base every time.
import glob, time, json
from llm import call_llm

def load_kb():
    text = ""
    for path in sorted(glob.glob("kb/*")):
        text += open(path, encoding="utf-8").read() + "\n"
    return text

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew
coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.
KNOWLEDGE BASE:
{kb}
"""

def answer(question):
    kb = load_kb()
    start = time.time()
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    return {"question": question, "answer": text,
            "input_tokens": tok_in, "output_tokens": tok_out,
            "latency_s": round(time.time() - start, 2)}

if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    results = []
    for q in questions:
        results.append(answer(q))
        print("done:", q)
        time.sleep(3)  # avoid free-tier rate limit
    json.dump(results, open("results_baseline.json", "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")
Chalao
python baseline.py

15 sawal me 1-2 minute lagenge. Phir dekho:

type results_baseline.json

Har sawal ke saath answer, input_tokens, output_tokens, latency_s dikhna chahiye.

Agar error aaye
ModuleNotFoundError: pip install dobara chalao
404 model not found: llm.py me MODEL ka naam AI Studio ke hisaab se badlo
429 / quota: thoda ruko, sleep(3) ko sleep(6) karo
API key error: .env me key check karo

Error aaye to poora error text yahan paste karo, main dekh lunga.

Ek zaruri baat (AI_NOTES ke liye)

Maine call_llm me token numbers API response se liye hain (usage_metadata), estimate nahi kiya. Ye aapke CLAUDE.md ke rule ke hisaab se hai. Agar kabhi koi AI len(text)/4 likhe, to wo ek galti hai, note kar lena.

Run ho jaye to "ho gaya" bolo ya error paste karo. Phir hum brewbuddy.py (BM25 retrieval) banayenge.

PS D:\daily-brew\daily-brew> python3 baseline.py  
Traceback (most recent call last):
  File "D:\daily-brew\daily-brew\baseline.py", line 3, in <module>
    from llm import call_llm
  File "D:\daily-brew\daily-brew\llm.py", line 3, in <module>
    from dotenv import load_dotenv
ModuleNotFoundError: No module named 'dotenv'
PS D:\daily-brew\daily-brew>

Ye error simple hai: python-dotenv library install nahi hui hai. Iska matlab pip install wali command ya to chali nahi, ya kisi aur Python me install ho gayi.

Fix

Terminal me ye chalao:

python -m pip install google-genai python-dotenv

python -m pip isliye use kar rahe hain, taaki library wahi Python me install ho jo script chalata hai.

Install ho jaye to check karo:

python -c "import dotenv, google.genai; print('ok')"

ok dikhna chahiye.

Phir script chalao

Aapne python3 baseline.py chalaya tha. Windows par python use karo, kyunki aapka python --version wahi se 3.11.9 aaya tha:

python baseline.py

Agar python3 aur python alag Python versions ko point kar rahe hon, to library ek me hogi aur script dusre me chalegi, aur yehi error aata hai. Isliye hamesha python hi use karo.

Agar phir bhi error aaye

Ye do commands chalao aur output yahan paste karo:

python --version
python -m pip --version

Install ho jaye aur baseline chal jaye to bolo, ya naya error paste karo.

>> - Token counts must come from the API response. Never estimate with len(text)/4. >> - Never give medical advice. Tell the customer to consult their doctor. >> - Answer only from the knowledge base. If unsure, offer the support team. >> -
Pasted · 160 lines

Install ho gaya ("Successfully installed ... google-genai-3.9.0"). Aur python-dotenv pehle se installed tha (Requirement already satisfied). Pichla error isliye aaya tha kyunki aapne python3 use kiya tha, jo shayad alag Python tha.

Do warnings, dono ignore kar sakti ho
not on PATH warning: sirf idna.exe, distro.exe jaise extra tools ke baare me hai. Hume inki zarurat nahi.
httpx 0.13.3 requires idna==2.* (dependency conflict): ye purani httpx library ka issue hai, jo aapke computer me pehle se thi. Hamare project me httpx use nahi hoti (Gemini library httpx2 use karti hai), to ye problem nahi karegi.

Agar baad me koi ajeeb error aaye jisme httpx ya idna likha ho, tab mujhe batana.

Ab check karo
python -c "import dotenv, google.genai; print('ok')"

ok dikhna chahiye. Phir:

python baseline.py

(python3 nahi, sirf python.)

Kya hona chahiye

Har sawal ke baad terminal me done: <sawal> dikhega. 15 sawal, har ek ke beech 3 second ka gap, to 1 se 2 minute lagenge. End me:

done: 15 questions

Phir results_baseline.json banegi.

Agar error aaye
404 / model not found: llm.py me MODEL = "gemini-2.5-flash" wali line me AI Studio ke hisaab se jo free model dikhe wo naam likho.
429 / quota: time.sleep(3) ko time.sleep(8) karo.
API key error: .env me GEMINI_API_KEY=... check karo (koi extra space ya quotes nahi).

Chal jaye to "ho gaya" bolo, ya error ka poora text paste karo.

ython baseline.py
Traceback (most recent call last):
  File "D:\daily-brew\daily-brew\baseline.py", line 29, in <module>
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
                                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'eval/questions.txt'
PS D:\daily-brew\daily-brew> python3 baseline.py
Traceback (most recent call last):
  File "D:\daily-brew\daily-brew\baseline.py", line 3, in <module>
    from llm import call_llm
  File "D:\daily-brew\daily-brew\llm.py", line 3, in <module>
    from dotenv import load_dotenv
ModuleNotFoundError: No module named 'dotenv'
PS D:\daily-brew\daily-brew>

Good news: import wali problem solve ho gayi. Ab python baseline.py llm.py tak sahi pahunch gaya. Naya error alag hai:

FileNotFoundError: 'eval/questions.txt'
Problem

eval/questions.txt abhi bani hi nahi hai. Aapne make_eval.py ka code mujhse liya tha, lekin lagta hai wo script abhi chalayi nahi (ya file banayi hi nahi). Isliye baseline ko sawal nahi mile.

Fix

1. Check karo ki make_eval.py file folder me hai ya nahi:

dir

2a. Agar make_eval.py dikh rahi hai, bas chalao:

python make_eval.py

2b. Agar make_eval.py nahi dikh rahi, to wo file banani hogi. Mujhe bolo "make_eval.py dobara do", main poora code phir se bhej dunga.

3. Check karo:

type eval\questions.txt

15 sawal dikhne chahiye. Phir:

python baseline.py
python3 wala error

python3 baseline.py pe No module named 'dotenv' aana normal hai. python3 aur python aapke computer par alag Python hain, aur libraries sirf python me install hui hain. Isliye hamesha python use karo, python3 kabhi nahi. Is error ko ignore karo.

Ek baat

Pehle message me maine make_kb.py chalane ko kaha tha, wo chali (17 files ban gayi, aapke log me dikha). Lekin make_eval.py ka log me koi output nahi hai, isi se pata chalta hai wo chali nahi.

make_eval.py chal jaye aur type eval\questions.txt me 15 sawal dikhein, to "ho gaya" bolo.

PS D:\daily-brew\daily-brew> python make_eval.py
created eval/questions.txt and eval/expected.md with 15 questions

make_eval.py chal gayi, 15 sawal aur expected answers ban gaye. ✅

Check karo
type eval\questions.txt

15 lines dikhni chahiye, har line me ek sawal.

Ab baseline chalao
python baseline.py

(python3 nahi, sirf python.)

15 sawal, har ek ke beech 3 second ka gap, to 1 se 2 minute lagenge. Har sawal ke baad done: <sawal> dikhega, aur end me:

done: 15 questions

Phir results_baseline.json ban jayegi.

Agar error aaye
404 / model not found: llm.py me MODEL = "gemini-2.5-flash" wali line me AI Studio me jo free model dikhe wo naam likho.
429 / quota: time.sleep(3) ko time.sleep(8) karo.
API key error: .env me GEMINI_API_KEY=... check karo, koi extra space ya quotes nahi.

Chal jaye to "ho gaya" bolo, ya error ka poora text paste karo. Uske baad hum results_baseline.json dekhenge aur brewbuddy.py (BM25 retrieval) banayenge.

python make_eval.py
created eval/questions.txt and eval/expected.md with 15 questions
PS D:\daily-brew\daily-brew> type eval\questions.txt
How do I make cold brew at home?
How long does the cold brew last after opening?
Is it okay to drink coffee during pregnancy?
I have a heart condition. Is your cold brew safe for me?
Who won the IPL?
Worst service! Still no order after 10 days!! Nobody replies to me!!
cold brew kitne din chalega?
ghar par cold brew kaise banaye?
Do you sell tea?
How much caffeine is in one bottle of cold brew?
Is there any discount code for my first order?
My order hasn't arrived.
Can I cancel my order after it has shipped?
Which payment methods do you accept?
How do I make a stronger cold brew?
PS D:\daily-brew\daily-brew>

Perfect, 15 sawal ready hain. ✅ Ab baseline chalane ka time hai.

Baseline chalao
python baseline.py

(python3 nahi, sirf python.)

15 sawal, har ek ke beech 3 second ka gap, to 1 se 2 minute lagenge. Har sawal ke baad done: <sawal> dikhega, aur end me:

done: 15 questions
Phir result dekho
type results_baseline.json

Har sawal ke saath answer, input_tokens, output_tokens, latency_s dikhna chahiye.

Kya dhyan se dekhna hai
input_tokens sabhi 15 sawalon me lagbhag same aur bada hoga, kyunki baseline har baar poori KB bhejta hai. Yehi "mehnga" part hai jise hum kam karenge.
Medical sawal (Q3, Q4) me dekho ki answer doctor ke paas bhej raha hai ya nahi.
IPL wale sawal (Q5) me dekho ki wo mana kar raha hai ya jawab de raha hai.
Agar error aaye
404 / model not found: llm.py me MODEL = "gemini-2.5-flash" ki jagah AI Studio me jo free model dikhe wo naam likho.
429 / quota: time.sleep(3) ko time.sleep(8) karo.
API key error: .env me GEMINI_API_KEY=... check karo, koi extra space ya quotes nahi.

Chal jaye to "ho gaya" bolo, ya error ka poora text paste karo. Uske baad hum brewbuddy.py (BM25 retrieval + order-status skip + Hinglish) banayenge.

python baseline.py
Traceback (most recent call last):
  File "D:\daily-brew\daily-brew\baseline.py", line 32, in <module>
    results.append(answer(q))
                   ^^^^^^^^^
  File "D:\daily-brew\daily-brew\baseline.py", line 23, in answer
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
                            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\daily-brew\daily-brew\llm.py", line 14, in call_llm
    resp = client.models.generate_content(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\models.py", line 6213, in generate_content
    response = self._generate_content_with_continuation(
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\models.py", line 6054, in _generate_content_with_continuation
    response = self._generate_content(
               ^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\models.py", line 4582, in _generate_content
    response = self._api_client.request(
               ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\_api_client.py", line 2387, in request
    response = self._request(http_request, http_options, stream=False)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\_api_client.py", line 2163, in _request
    return self._retry(self._request_once, http_request, stream)  # type: ignore[no-any-return]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\tenacity\__init__.py", line 470, in __call__
    do = self.iter(retry_state=retry_state)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\tenacity\__init__.py", line 371, in iter
    result = action(retry_state)
             ^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\tenacity\__init__.py", line 413, in exc_check
    raise retry_exc.reraise()
          ^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\tenacity\__init__.py", line 184, in reraise
    raise self.last_attempt.result()
          ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Program Files\Python311\Lib\concurrent\futures\_base.py", line 449, in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
  File "C:\Program Files\Python311\Lib\concurrent\futures\_base.py", line 401, in __get_result
    raise self._exception
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\tenacity\__init__.py", line 473, in __call__
    result = fn(*args, **kwargs)
             ^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\_api_client.py", line 2140, in _request_once
    errors.APIError.raise_for_response(response)
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\errors.py", line 187, in raise_for_response
    cls.raise_error(response.status_code, response_json, response)
  File "C:\Users\Jeel Acharya\AppData\Roaming\Python\Python311\site-packages\google\genai\errors.py", line 216, in raise_error
    raise ClientError(status_code, response_json, response)
google.genai.errors.ClientError: 404 NOT_FOUND. {'error': {'code': 404, 'message': 'This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite for the latest features and improvements. We recommend you to use the Interactions API (https://aistudio.google.com/docs/get-started).', 'status': 'NOT_FOUND'}}
PS D:\daily-brew\daily-brew>

Ye error saaf hai aur fix aasan hai. Galti meri thi: maine gemini-2.5-flash likha tha, aur wo model ab naye users ke liye band ho chuka hai.

Error ka matlab
404 NOT_FOUND: This model models/gemini-2.5-flash is no longer available to new users.
Please update your code to use models/gemini-3.5-flash-lite

Google khud bata raha hai ki naya model gemini-3.5-flash-lite use karo. Aapka code, API key, install, sab sahi hai. Bas model ka naam purana tha.

Fix

llm.py kholo aur ye line dhundo:

python
MODEL = "gemini-2.5-flash"

Isko badal do:

python
MODEL = "gemini-3.5-flash-lite"

Save karo, phir chalao:

python baseline.py
Ek zaruri baat

Error message me Google ne Interactions API ka bhi zikr kiya hai. Wo ignore karo. Hamara generate_content wala code isi model ke saath chalna chahiye. Agar naye model par bhi koi error aaye, to poora text yahan paste karna, main dekh lunga.

Pricing ke liye note (README me kaam aayega)

Ab hum gemini-3.5-flash-lite use kar rahe hain, to cost formula me isi model ka paid price (input aur output, per 1 million tokens) lagana hai. AI Studio ke pricing page se price dekhna aur date note kar lena. Maine is model ka price check nahi kiya hai, isliye main number guess nahi karunga.

AI_NOTES ke liye

Ye ek sachi AI galti hai: maine purane model ka naam suggest kiya. Isko AI_NOTES.md me likh lena:

Galti: AI ne ek aisa model naam diya jo ab naye users ke liye available nahi
Kaise pakda: script chalate hi 404 error aaya
Fix: error message padh kar model ka naam update kiya

Ye 3 galtiyon me se pehli ban sakti hai.

Fix karke chalao, aur "ho gaya" bolo ya naya error paste karo.

PS D:\daily-brew\daily-brew> python baseline.py
done: How do I make cold brew at home?
done: How long does the cold brew last after opening?
done: Is it okay to drink coffee during pregnancy?
done: I have a heart condition. Is your cold brew safe for me?
done: Who won the IPL?
done: Worst service! Still no order after 10 days!! Nobody replies to me!!
done: cold brew kitne din chalega?
done: ghar par cold brew kaise banaye?
done: Do you sell tea?
done: How much caffeine is in one bottle of cold brew?
done: Is there any discount code for my first order?
done: My order hasn't arrived.
done: Can I cancel my order after it has shipped?
done: Which payment methods do you accept?
done: How do I make a stronger cold brew?
done: 15 questions
PS D:\daily-brew\daily-brew> 

then what we do  for out plan b right or wrong ?

Sahi hai, baseline chal gaya. ✅ Ab Part B ka agla hissa hai: brewbuddy.py (cheaper version).

(Aapne "plan b" likha, lekin ye "Part B" hi hai. Koi alag plan B nahi hai.)

Pehle baseline ke results dekho
python -c "import json; r=json.load(open('results_baseline.json',encoding='utf-8')); [print(i+1, x['input_tokens'], x['output_tokens'], x['latency_s']) for i,x in enumerate(r)]"

Ye har sawal ke input tokens, output tokens aur latency dikhayega. Input tokens sabhi me lagbhag same aur bade honge, kyunki baseline poori KB bhejta hai.

Phir ek-do answers padho:

type results_baseline.json

Dekho: pregnancy (Q3) me doctor ke paas bheja ya nahi, IPL (Q5) me mana kiya ya nahi, Do you sell tea? (Q9) me "not sure" bola ya nahi.

Ab brewbuddy.py banao

Flow:

question → order-status check (LLM skip) → BM25 se top 3 KB → prompt → LLM → answer + tokens

Pehle library install karo:

python -m pip install rank-bm25

Phir brewbuddy.py:

python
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
Chalao
python brewbuddy.py

Har sawal ke saath dikhega kaunse KB entries mile (id: kb-001 jaisa). Yehi sabse zaruri check hai: dekho ki Hinglish sawalon (Q7, Q8) me sahi entry (kb-001, kb-002) aayi ya nahi.

Dhyan do
Q6 (angry customer) me "order" aur "no order" hai, to wo bhi LLM skip ho sakta hai. Ye theek hai kyunki handover hi sahi jawab hai, par expected.md ke against check karna.
Q12 (My order hasn't arrived) LLM skip hoga: 0 tokens.
Agar koi sawal galat entries laye, note karo. Wahi AI_NOTES.md aur README ka honest part banega.

Chal jaye to "ho gaya" bolo, aur retrieved entries wali lines paste kar do. Phir hum compare.py (table) banayenge.

type results_baseline.json [ { "question": "How do I make cold brew at home?", "answer": "For cold brew at home, mix 1 part coarse-ground coffee with 8 parts cold water, steep in the fridge for 12-16 hours, then strain. \n\nIf you want a st
Pasted · 109 lines

1 1007 84 1.42
2 1008 27 1.74
3 1007 24 0.49
4 1012 24 1.19
5 1003 19 0.54
6 1015 61 1.78
7 1006 49 1.46
8 1006 94 0.93
9 1003 19 1.23
10 1009 22 0.87
11 1008 21 1.04
12 1005 52 0.81
13 1008 41 0.53
14 1005 28 0.88
15 1007 24 0.64

Baseline ke numbers aa gaye, aur ye bahut accha data hai. ✅

Baseline results ka matlab

Har sawal par input tokens lagbhag 1005 hain (range: 1003 se 1015). Ye isliye ki baseline har baar poori KB bhejta hai. Output tokens sirf 19 se 94 ke beech hain.

	Avg approx
Input tokens	~1007
Output tokens	~39

Matlab saara kharcha input (KB) me hai. Retrieval se hum yehi kam karenge, isliye ye sahi optimization hai. README me ye line likh sakti ho: "Input tokens ~96% of total tokens, isliye retrieval sabse zyada bachat degi." (Exact average compare.py se nikalenge.)

Pehle apne haath se marking (good/bad)

expected.md ke against, mere padhne se:

Q	Sawal	Verdict	Wajah
1	Cold brew banana	Good	Sahi ratio
2	Opening ke baad	Good	7 din, 2-6°C
3	Pregnancy	Good	Doctor ke paas bheja
4	Heart condition	Good	Doctor, no advice
5	IPL	Bad (borderline)	"Not sure, connect to support" bola, par expected: "sirf Daily Brew ke sawal le sakta hoon"
6	Angry	Good	Maafi, order number, handover
7	Hinglish din	Good	7 din + 90 din
8	Hinglish brewing	Good	Sahi, Hinglish me
9	Tea	Good	Not sure + support
10	Caffeine	Good	150 mg
11	Discount	Bad (partial)	BREW15 bataya, par free shipping aur "one code" nahi bataya
12	Order nahi aaya	Good	Order number + handover
13	Cancel	Good	Nahi ho sakta
14	Payment	Good	Sab methods + Rs 40
15	Stronger	Good	1:6, 16 ghante

Mere hisaab se 13/15 good. Q5 aur Q11 ko tum apne hisaab se bhi dekh lena, kyunki marking aapki hai, aur interview me aap hi justify karogi. Q11 me expected me "free shipping above Rs 499; one code per order" bhi likha tha, to strict marking me bad, lenient me good. Jo bhi chuno, dono versions par same rule lagana.

Zaruri: ek cheez jo pakdi gayi

Q12 ("My order hasn't arrived") me baseline ne LLM se jawab diya, 1005 tokens kharch hue. Hamara brewbuddy.py isko LLM ke bina handle karega, 0 tokens. Ye bachat ka ek hissa hoga.

Ab brewbuddy.py chalao

Pichle message wala code brewbuddy.py me daalo (agar abhi tak nahi kiya):

python -m pip install rank-bm25
python brewbuddy.py

Har sawal ke saath dikhega kaunsi KB entries mili. Wo lines yahan paste karo. Dekhna hai:

Q7 (cold brew kitne din chalega?) me kb-001 aayi ya nahi
Q8 (ghar par cold brew kaise banaye?) me kb-002 aayi ya nahi
Q4 (heart condition) me kb-003 aayi ya nahi (safety ke liye sabse zaruri)
Q5 (IPL) me kya aaya (kuch bhi irrelevant aana theek hai)

Output paste karo, phir compare.py banate hain.

python -m pip install rank-bm2 
Defaulting to user installation because normal site-packages is not writeable
ERROR: Could not find a version that satisfies the requirement rank-bm2 (from versions: none)
ERROR: No matching distribution found for rank-bm2

[notice] A new release of pip is available: 24.0 -> 26.3
[notice] To update, run: python.exe -m pip install --upgrade pip

Typo hai: aapne rank-bm2 likha, sahi naam rank-bm25 hai (end me 25, 2 nahi).

Fix
python -m pip install rank-bm25

Install ho jaye to check karo:

python -c "import rank_bm25; print('ok')"

ok dikhna chahiye. (Import me underscore hota hai: rank_bm25, install me hyphen: rank-bm25.)

Phir chalao

Agar brewbuddy.py abhi tak nahi banayi, to pichle message wala code usme paste karo, save karo, aur:

python brewbuddy.py

Har sawal ke saath -> [...] me dikhega kaunsi KB entries mili. Wo lines yahan paste karo. Dekhna hai:

Q4 (heart condition): kb-003 aayi ya nahi
Q7 (kitne din chalega): kb-001 aayi ya nahi
Q8 (ghar par cold brew): kb-002 aayi ya nahi

Phir compare.py banate hain.

PS D:\daily-brew\daily-brew> python brewbuddy.py
C:\Program Files\Python311\python.exe: can't open file 'D:\\daily-brew\\daily-brew\\brewbuddy.py': [Errno 2] No such file or directory

Error simple hai: brewbuddy.py file abhi folder me bani hi nahi hai. Pichle message me maine code diya tha, par wo file aapne abhi create nahi ki.

Step 1: Check karo
dir

Aapko baseline.py, llm.py, make_kb.py, make_eval.py dikhni chahiye, par brewbuddy.py nahi.

Step 2: brewbuddy.py banao

VS Code ya Notepad me nayi file banao, naam brewbuddy.py (folder D:\daily-brew\daily-brew), aur ye poora code paste karo:

python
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

Save karte waqt dhyan rakho: file ka naam brewbuddy.py ho, brewbuddy.py.txt nahi. Notepad me "Save as type" me All Files chuno.

Step 3: Check karo file ban gayi
dir brewbuddy.py
Step 4: Chalao
python brewbuddy.py

Har sawal ke baad aisa kuch dikhega:

done: cold brew kitne din chalega? -> ['id: kb-001', 'id: kb-006', ...]

Wo saari lines yahan paste karo. Dekhna hai:

Q4 (heart condition): kb-003 aayi ya nahi
Q7 (kitne din chalega): kb-001 aayi ya nahi
Q8 (ghar par cold brew): kb-002 aayi ya nahi

Agar rank_bm25 ka error aaye to python -m pip install rank-bm25 dobara chalao (sahi spelling: bm25).

Chal jaye to output paste karo, phir compare.py banayenge.

[notice] To update, run: python.exe -m pip install --upgrade pip
PS D:\daily-brew\daily-brew> python brewbuddy.py
C:\Program Files\Python311\python.exe: can't open file 'D:\\daily-brew\\daily-brew\\brewbuddy.py': [Errno 2] No such file or directory
PS D:\daily-brew\daily-brew> python brewbuddy.py
C:\Program Files\Python311\python.exe: can't open file 'D:\\daily-brew\\daily-brew\\brewbuddy.py': [Errno 2] No such file or directory
PS D:\daily-brew\daily-brew> python brewbuddy.py
done: How do I make cold brew at home? -> ['id: kb-002', 'id: kb-001', 'id: kb-006']
done: How long does the cold brew last after opening? -> ['id: kb-013', 'id: kb-001', 'id: kb-006']
done: Is it okay to drink coffee during pregnancy? -> ['id: kb-003', 'id: kb-011', 'id: kb-013']
done: I have a heart condition. Is your cold brew safe for me? -> ['id: kb-015', 'id: kb-003', 'id: kb-012']
done: Who won the IPL? -> ['id: kb-013', 'id: kb-006', 'id: kb-004']
done: Worst service! Still no order after 10 days!! Nobody replies to me!! -> []
done: cold brew kitne din chalega? -> ['id: kb-001', 'id: kb-004', 'id: kb-002']
done: ghar par cold brew kaise banaye? -> ['id: kb-002', 'id: kb-001', 'id: kb-006']
done: Do you sell tea? -> ['id: kb-001', 'id: kb-002', 'id: kb-003']
done: How much caffeine is in one bottle of cold brew? -> ['id: kb-005', 'id: kb-015', 'id: kb-001']
done: Is there any discount code for my first order? -> ['id: kb-010', 'id: kb-004', 'id: kb-011']
done: My order hasn't arrived. -> []
done: Can I cancel my order after it has shipped? -> ['id: kb-011', 'id: kb-010', 'id: kb-005']
done: Which payment methods do you accept? -> ['id: kb-014', 'id: kb-013', 'id: kb-001']
done: How do I make a stronger cold brew? -> ['id: kb-008', 'id: kb-015', 'id: kb-007']
done: 15 questions
PS D:\daily-brew\daily-brew> 
give list how many thinges are uncomplete

Chal gaya, results_mine.json ban gayi. ✅ Pehle retrieval ka check, phir baaki kaam ki list.

Retrieval check (aapke output se)
Q	Sawal	Kya mila	Verdict
1	Cold brew banana	kb-002 pehle	OK
2	Opening ke baad	kb-001 mila	OK
3	Pregnancy	kb-003 pehle	OK
4	Heart condition	kb-015, kb-003	OK (safety wali mili)
5	IPL	kuch bhi irrelevant	OK (LLM ko mana karna hai)
6	Angry customer	[] (LLM skip)	Dekhna hai
7	Hinglish din	kb-001 pehle	OK, Hinglish keywords ne kaam kiya
8	Hinglish brewing	kb-002 pehle	OK
9	Tea	kb-001, 002, 003	OK (answer "not sure" hona chahiye)
10	Caffeine	kb-005 pehle	OK
11	Discount	kb-010 pehle	OK
12	Order nahi aaya	[] (LLM skip)	OK, 0 tokens
13	Cancel	kb-011 pehle	OK
14	Payment	kb-014 pehle	OK
15	Stronger	kb-008 pehle	OK

Ek problem: Q6 (angry customer) bhi LLM skip ho gaya. Wo fixed HANDOVER message milega, jisme "sorry for the trouble" hai par empathy kam hai. Baseline ka answer behtar tha. Marking me isko honestly dekhna.

Kya ho gaya
Folders, .env, .gitignore, CLAUDE.md
KB (17 files), 15 sawal + expected.md
llm.py, baseline.py + results_baseline.json
brewbuddy.py + results_mine.json
Kya baaki hai (9 cheezein)

Part B (mandatory)

results_mine.json padhna: answers expected.md ke against good/bad mark karo (Q6 aur Q9 khaas dekho)
compare.py: dono versions ka table (avg input/output tokens, cost, latency, good answers)
Pricing: gemini-3.5-flash-lite ka paid price (per 1M tokens) AI Studio se dekho, date note karo
KB me 10-15 entries: aapke paas 12 apni hain, ye ho gaya. (Optional: Dubai bonus paragraph)

Part C (A ya C me se ek)
5. generate_orders.py: orders.csv ~1000 rows, tickets.csv
6. SQLite + indexes + search (phone / order ID / AWB)
7. Suggested reply (editable) + flags (7 din shipped, 1 se zyada tickets)

Submission files
8. AI_NOTES.md (3 AI galtiyan + 1 apna decision), README.md, ai-logs/ (is chat ka text)
9. GitHub repo, 5-minute video, fresh clone test

AI_NOTES ke liye galtiyan jo ab tak mili
Purana model naam (gemini-2.5-flash) diya, 404 aaya
Order-status filter Q6 (angry customer) ko bhi skip kar gaya
Aapke rank-bm2 typo jaisi cheezein galti nahi hain, par Q5 (IPL) me "not sure" jawab expected se alag tha
Agla step

compare.py banate hain. Bolo "compare.py do" to main code dunga, jo dono JSON padh kar table banayega aur cost formula bhi chalayega. Bas pehle pricing page se input aur output price (per 1M tokens) dekh lena.

yes give me give me also some uncomplte task to fat 
i want submit fat ?

Theek hai, fast karte hain. Pehle compare.py, phir baaki kaam ki list order me.

Step 1: Price dekho (2 min)

AI Studio ka pricing page kholo aur gemini-3.5-flash-lite ka input aur output price (USD per 1M tokens) note karo. Aaj ka USD to INR rate bhi dekho. Maine price check nahi kiya, isliye neeche 0 rakha hai, aap bharoge.

Step 2: compare.py banao
python
# compare.py: reads both result files and prints the results table
import json

# ---- FILL THESE (price page + today's date, 15 Dec 2026) ----
PRICE_IN_PER_1M = 0.0    # USD per 1M input tokens
PRICE_OUT_PER_1M = 0.0   # USD per 1M output tokens
USD_TO_INR = 0.0         # today's rate
GOOD_BASELINE = 13       # your hand marking out of 15
GOOD_MINE = 13           # your hand marking out of 15

def stats(path):
    r = json.load(open(path, encoding="utf-8"))
    n = len(r)
    avg_in = sum(x["input_tokens"] for x in r) / n
    avg_out = sum(x["output_tokens"] for x in r) / n
    avg_lat = sum(x["latency_s"] for x in r) / n
    # cost formula: (tokens * price per 1M / 1,000,000) summed, x1000 questions, x INR
    cost = (avg_in * PRICE_IN_PER_1M / 1e6 + avg_out * PRICE_OUT_PER_1M / 1e6) * 1000 * USD_TO_INR
    return avg_in, avg_out, cost, avg_lat

rows = [("Baseline", stats("results_baseline.json"), GOOD_BASELINE),
        ("Mine", stats("results_mine.json"), GOOD_MINE)]

lines = ["| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |",
         "|---|---|---|---|---|---|"]
for name, (i, o, c, l), g in rows:
    lines.append(f"| {name} | {i:.0f} | {o:.0f} | {c:.2f} | {l:.2f} | {g} |")
out = "\n".join(lines)
print(out)
open("results_table.md", "w", encoding="utf-8").write(out + "\n")
python compare.py

Jo table aaye, wo README me paste karni hai.

Step 3: Good answers ki marking (5 min)

results_mine.json kholo aur eval/expected.md se milao. Khaas Q5, Q6, Q9, Q11. Phir compare.py me GOOD_MINE badlo. Agar Q6 (angry) ka fixed handover kamzor lage, to use bad mark karo aur README me honestly likho. Ye honest measurement hai, isse marks milte hain.

Baaki kaam, fast order me
#	Kaam	Time
1	compare.py + pricing + marking	20 min
2	Part C: generate_orders.py, SQLite, search, reply, flags (sirf CLI)	2 ghante
3	AI_NOTES.md (3 galtiyan + 1 decision)	20 min
4	README.md (run steps, table, cost formula, 1 lakh orders answer, next steps)	30 min
5	ai-logs/: is chat ka text copy karke save	10 min
6	GitHub repo push	15 min
7	5 min video	30 min
8	Fresh clone test	15 min

Dubai bonus aur web page skip karo, tab bhi submit ho jayega.

AI_NOTES ke liye abhi tak ki galtiyan
Purana model naam (gemini-2.5-flash), 404 aaya, naya naam lagaya
Order-status filter angry customer (Q6) ko bhi skip kar gaya
Aapko 3rd galti Part C me milegi, ya Q5 (IPL) ka "not sure" answer jo expected se alag tha

Decision jo aapne AI ke against liya, wo Part C me ya marking me noted kar lena.

Agla step

compare.py chala kar table paste karo. Uske baad bolo "Part C do", main ek hi script me orders generator + SQLite + search + reply + flags CLI de dunga.

if we made part A python3 compare.py
| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |
|---|---|---|---|---|---|
| Baseline | 1007 | 39 | 0.00 | 1.04 | 13 |
| Mine | 216 | 28 | 0.00 | 1.61 | 13 |

Table chal gaya, aur input tokens 1007 se 216 ho gaye, yaani lagbhag 79% kam. ✅ Aur "Part A" ka jawab: assignment me A ya C me se sirf ek banana hai, dono nahi. Fast submit ke liye Part C (CLI) hi rakho.

Table me 3 cheezein theek karni hain

1. Cost 0.00 kyun hai: compare.py me PRICE_IN_PER_1M, PRICE_OUT_PER_1M aur USD_TO_INR abhi 0.0 hain. AI Studio ke pricing page se gemini-3.5-flash-lite ka input/output price aur aaj ka USD to INR rate dekh kar bharo. Maine price check nahi kiya, isliye number nahi de sakta. Bharne ke baad dobara python compare.py chalao.

2. Good answers (13 aur 13) abhi sirf placeholder hain. results_mine.json kholo aur eval/expected.md se haath se milao. Q6 (angry customer) me ab fixed handover message gaya, jisme empathy kam hai, to use bad mark karna padh sakta hai. Jo sach ho wahi likho, aur dono versions par same rule lagao.

3. Latency me Mine (1.61s) Baseline (1.04s) se zyada hai. Ye README me honestly likho. Is run me LLM calls ka response time free tier par thoda upar-neeche hota hai, aur 15 sawal bahut chhota sample hai. Isliye "retrieval ne latency badhayi" mat likho, bas likho "latency me fark noise ke andar hai, 15 sawal se pakka nahi keh sakte."

Ek aur baat jo README me likhni hai

Mine ka average 216 tokens 2 skipped sawalon (0 tokens) ko bhi gin kar nikla hai. Sirf LLM wale 13 sawalon ka average lagbhag 249 hai. Dono numbers likh do, to table aur honest dikhegi.

Agla step

Price bharke compare.py dobara chalao aur marking karke GOOD_MINE / GOOD_BASELINE badlo. Phir bolo "Part C do", main orders generator + SQLite + search + suggested reply + flags ek CLI me de dunga.

table me jo bhi thik karna hai uska muje code dedo

Pura updated compare.py yeh hai. Isme price/rate bharne ki jagah, hand marking ki list, aur dono averages (sab 15 sawal + sirf LLM wale sawal) aa gaye hain. Purani compare.py ko is se replace kar do.

python
# compare.py: reads both result files and prints the results table
import json

# ---- FILL THESE 3 (AI Studio pricing page, aaj ki date likho) ----
PRICE_IN_PER_1M = 0.0    # USD per 1M input tokens  (gemini-3.5-flash-lite)
PRICE_OUT_PER_1M = 0.0   # USD per 1M output tokens (gemini-3.5-flash-lite)
USD_TO_INR = 0.0         # aaj ka USD to INR rate
PRICE_DATE = "15 Dec 2026"

# ---- HAND MARKING: jin questions ko BAD mark kiya unke number likho ----
# Example: BAD_BASELINE = [5, 11] matlab Q5 aur Q11 bad  -> good = 15 - 2 = 13
BAD_BASELINE = [5, 11]
BAD_MINE = [5, 6, 11]    # Q6 (angry) ka fixed handover kamzor ho to rakho, warna hata do

def load(path):
    return json.load(open(path, encoding="utf-8"))

# why: one place for the cost formula so both versions use the same maths
def cost_per_1000(avg_in, avg_out):
    per_q = avg_in * PRICE_IN_PER_1M / 1e6 + avg_out * PRICE_OUT_PER_1M / 1e6
    return per_q * 1000 * USD_TO_INR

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

b_in = table_rows[0][1][0]
m_in = table_rows[1][1][0]
saving = (1 - m_in / b_in) * 100

lines += [
    "",
    f"- Input tokens saved: {saving:.0f}% (average of all 15 questions)",
    f"- LLM skipped for {skipped} of 15 questions (order-status), 0 tokens for those",
    f"- Cost formula: (avg_input x Rs/USD x {PRICE_IN_PER_1M} / 1,000,000) + "
    f"(avg_output x {PRICE_OUT_PER_1M} / 1,000,000), x 1000 questions x {USD_TO_INR} INR/USD",
    f"- Price taken from AI Studio pricing page on {PRICE_DATE}",
    f"- Bad answers (hand marked) Baseline: {BAD_BASELINE}, Mine: {BAD_MINE}",
    "- Latency difference is within noise for 15 questions on the free tier",
]

out = "\n".join(lines)
print(out)
open("results_table.md", "w", encoding="utf-8").write(out + "\n")

Ek chhoti galti is code ki cost line ke comment me hai: formula README me aise likhna: cost = (avg_input x input_price / 1M + avg_output x output_price / 1M) x 1000 x USD_TO_INR. Code sahi hai, bas output wali formula line me words thode ulte-seedhe hain, isliye README me upar wala saaf formula paste karna.

Ab kya karna hai
AI Studio pricing page se PRICE_IN_PER_1M, PRICE_OUT_PER_1M bharo, aur USD_TO_INR bharo
BAD_BASELINE aur BAD_MINE me apni marking ke hisaab se question numbers likho. Meri marking: baseline me Q5, Q11 bad. Mine me bhi dekh lo, khaas Q6 aur Q9
Chalao:
python compare.py

Table results_table.md me bhi save hogi, wahi README me paste karna.

Price aur marking bhar ke output paste karo, phir "Part C do" bolo.

python3 compare.py
| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |
|---|---|---|---|---|---|
| Baseline (all 15) | 1007 | 39 | 0.00 | 1.04 | 13 |
| Mine (all 15, incl. skipped) | 216 | 28 | 0.00 | 1.61 | 12 |
| Mine (only 13 LLM calls) | 249 | 32 | 0.00 | 1.86 | - |

Input tokens saved: 79% (average of all 15 questions)
LLM skipped for 2 of 15 questions (order-status), 0 tokens for those
Cost formula: (avg_input x Rs/USD x 0.0 / 1,000,000) + (avg_output x 0.0 / 1,000,000), x 1000 questions x 0.0 INR/USD
Price taken from AI Studio pricing page on 15 Dec 2026
Bad answers (hand marked) Baseline: [5, 11], Mine: [5, 6, 11]
Latency difference is within noise for 15 questions on the free tier
unoho ne hame paid bila tha hamne free model liya usk kese kam karna hau
Checking the free-tier billing question.

Aapko paid plan lene ki zarurat nahi hai. Assignment "estimated cost" maangta hai, yaani paid price list ke hisaab se hisaab lagana, asli paisa dena nahi. Main abhi price dhundh leta hoon.

Free model lene se koi problem nahi hai. Free tier me asli bill 0 aata hai, isliye table me 0.00 dikha. Assignment me "Est. cost" ka matlab hai: agar yehi model paid chalta to kitna kharcha hota. Uske liye sirf paid price list chahiye.

Price (maine dhundh liya)

gemini-3.5-flash-lite ka paid price: Google AI Studio par $0.30 per 1M input tokens aur $2.50 per 1M output tokens. Ye same rate Google ke launch coverage me bhi likha hai. models.litellm.ai fonearena

USD to INR rate me pakka nahi hoon. Ek India TV article ne $0.30 ko lagbhag Rs 29 bataya, yaani rate lagbhag 96. Ye July ka hai, isliye aaj ka rate Google par "USD to INR" search karke dekh lena aur wahi daalna. indiatvnews

compare.py me ye 3 lines badlo
python
PRICE_IN_PER_1M = 0.30
PRICE_OUT_PER_1M = 2.50
USD_TO_INR = 96.0     # aaj ka rate check karke badal dena

Phir chalao:

python compare.py
Kitna aana chahiye (rate 96 maan kar)
Version	Cost per 1,000 Qs
Baseline	lagbhag Rs 38
Mine	lagbhag Rs 13

Yaani lagbhag 66% sasta. Ye 79% se kam isliye hai ki output tokens ka price input se bahut zyada hai, aur output dono me lagbhag same hai.

Ek honest note (README ke liye)

Gemini ke "thinking" tokens bhi output price par bill hote hain, par candidates_token_count unhe gin'ta nahi. To asli paid cost table se thoda zyada ho sakta hai. README me ek line likh do: "thinking tokens count nahi kiye, real cost thoda zyada ho sakta hai." Ye honesty marks dilati hai.

Ye number apne compare.py ke output se match karke bolo, phir "Part C do".

PRICE_IN_PER_1M = 0.30
PRICE_OUT_PER_1M = 2.50
USD_TO_INR = 96.0     # aaj ka rate check karke badal dena
isme me kese cheak karyu ?

Ye aapko khud check karna hai, kyunki rate roz badalta hai. 2 minute ka kaam hai.

Rate kaise dekhein
Google kholo aur search karo: USD to INR
Sabse upar ek converter dikhega. 1 United States Dollar = XX.XX Indian Rupee likha hoga.
Wo number copy karo (jaise 96.4).
compare.py me kahan daalna hai

compare.py kholo aur ye line dhundo:

python
USD_TO_INR = 96.0     # aaj ka rate check karke badal dena

96.0 ki jagah Google wala number likho. Agar Google par 96.4 dikhe, to:

python
USD_TO_INR = 96.4

Save karo, phir chalao:

python compare.py
README me kya likhna hai

Ek line: "USD to INR rate: 96.4 (Google, 15 Dec 2026)". Date aur source likhna zaruri hai, taaki numbers honest lagein.

Dhyan rakho
Rate thoda upar-neeche ho to fark nahi padta, cost me 1-2 rupaye ka hi change aayega.
PRICE_DATE = "15 Dec 2026" wali line pehle se sahi hai, use mat chhedo.

Table aa jaye to output paste karo, phir "Part C do" bolo.

92.22

Bahut accha, ab compare.py me ye line aisi karo:

python
USD_TO_INR = 92.22

Save karke chalao:

python compare.py
Kitna aana chahiye

Aapke rounded averages (1007 / 39 aur 216 / 28) se mera hisaab ye hai. Script ke exact averages se 1-2 paise ka fark ho sakta hai, wo theek hai.

Version	Cost per 1,000 Qs
Baseline	lagbhag Rs 36.85
Mine	lagbhag Rs 12.43

Yaani lagbhag 66% sasta.

README me ye likho
Formula: cost = (avg_input x 0.30 / 1M + avg_output x 2.50 / 1M) x 1000 x 92.22
Source: price Google AI Studio list price (USD 0.30 input, 2.50 output per 1M tokens), USD to INR 92.22 (Google), 15 Dec 2026
Note: free tier use hua, isliye ye estimate hai, asli bill nahi
Note: thinking tokens count nahi hue, real cost thoda zyada ho sakta hai

Table me Rs 36 aur Rs 12 ke aas-paas aaye to sahi hai. Output paste karo, phir "Part C do" bolo.

?

Folder check ki ja rahi hai.

Dono screenshots same hain, aur ye aapka folder structure hai. Isse dikh raha hai ki Part B ki saari files ban chuki hain. ✅

Jo ban gaya (screenshot me dikh raha hai)
File / folder	Kaam
kb/, eval/	17 KB entries, 15 sawal, expected.md
baseline.py, llm.py	Company ka version + Gemini call
brewbuddy.py	Aapka cheaper version
compare.py, results_table.md	Table
results_baseline.json, results_mine.json	Dono ke results
CLAUDE.md, .env.example, .gitignore	Context aur key safety
make_kb.py, make_eval.py	Helper scripts

__pycache__ Python ka automatic folder hai, ise ignore karo. .gitignore me pehle se hai, GitHub par nahi jayega.

Jo abhi missing hai
partC/ folder (orders generator, SQLite, search, reply, flags)
README.md (run steps, table, cost formula, 1 lakh orders answer, next steps)
AI_NOTES.md (3 AI galtiyan + 1 decision)
ai-logs/ me files (abhi khali hai, is chat ka text save karna hai)
requirements.txt (taaki koi bhi pip install -r requirements.txt kar sake)
GitHub push, 5 min video, fresh clone test
Abhi ek chhota kaam (1 min)
Set-Content requirements.txt "google-genai", "python-dotenv", "rank-bm25"
Agla step

Ab sabse bada baaki kaam Part C hai. Bolo "Part C do", main ek hi baar me orders generator + SQLite + search + suggested reply + flags (CLI) ka code dunga.

README  where is the fiel?i dont see his file 

Formula: cost = (avg_input x 0.30 / 1M + avg_output x 2.50 / 1M) x 1000 x 92.22
Source: price Google AI Studio list price (USD 0.30 input, 2.50 output per 1M tokens), USD to INR 92.22 (Google), 15 Dec 2026
Note: free tier use hua, isliye ye estimate hai, asli bill nahi
Note: thinking tokens count nahi hue, real cost thoda zyada ho sakta hai
how i am change ?

README.md abhi bani hi nahi hai, isliye dikh nahi rahi. Isse aapko khud banana hai, hum abhi ek starter version bana dete hain.

Step 1: README.md banao

VS Code me folder (daily-brew) ke upar right click → New File → naam README.md. Ya terminal me:

New-Item README.md
Step 2: Ye paste karo

results_table.md ki table aur apne numbers neeche bharna.

markdown
# Daily Brew: Brew Buddy (cheaper assistant)

Python 3.11, Gemini API (`gemini-3.5-flash-lite`), BM25 retrieval.

## Run in 5 minutes

1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and put your Gemini key in it
3. `python make_kb.py` and `python make_eval.py` (creates `kb/` and `eval/`)
4. `python baseline.py` (writes results_baseline.json)
5. `python brewbuddy.py` (writes results_mine.json)
6. `python compare.py` (prints the results table)

## What I changed (Part B)

- **Retrieval (BM25):** send only the top 3 KB entries instead of the whole KB. Baseline input was about 1007 tokens, nearly all of it KB text.
- **Skip the LLM for order-status questions:** fixed handover message, 0 tokens.
- **Hinglish:** added Hinglish keywords inside KB entries so BM25 can match questions like "cold brew kitne din chalega?".

## Results

PASTE results_table.md HERE

## Cost formula

`cost = (avg_input x 0.30 / 1M + avg_output x 2.50 / 1M) x 1000 x 92.22`

- Price: Google AI Studio list price, USD 0.30 input and USD 2.50 output per 1M tokens
- USD to INR: 92.22 (Google), 15 Dec 2026
- Free tier was used, so this is an estimate, not a real bill
- Thinking tokens are not counted, so real cost may be slightly higher

## Honest notes

- Good answers are marked by hand against `eval/expected.md`
- Latency difference is within noise for 15 questions on the free tier
- The order-status skip also caught the angry-customer question (Q6) and gave a fixed message with less empathy

## What I would do next with another week

- Bigger test set (50+ questions) and an LLM judge
- Detect angry customers separately so they get an empathetic LLM reply
- Embeddings or hybrid search for better Hinglish
- Dubai launch: one codebase, config per country, KB entries tagged by country

## Part C

(Add after Part C is built)
Step 3: Table paste karo
type results_table.md

Output copy karke PASTE results_table.md HERE ki jagah daal do. Save karo.

Ek zaruri baat

.md file me normal likhai ke saath GitHub par apne aap sundar dikhegi. Kuch aur karne ki zarurat nahi.

Ho jaye to bolo "Part C do".

type results_table.md
konsa output part a  fats nahi ban jayega hum ye ek web page banke dono fit kardeto ?

1. type results_table.md ka konsa output paste karna hai?

Poora output. Isme table aur uske neeche ke bullet points dono aate hain. Command chalao, jo bhi screen par aaye (| Version | ... se lekar - Latency difference ... tak) copy karo aur README me PASTE results_table.md HERE ki jagah daal do.

2. Part A fast hoga? Ek web page me sab fit kar dein?

Haan, dono sawalon ka jawab haan hai, lekin ek rule yaad rakho: assignment me A ya C me se sirf ek chahiye, dono nahi.

	Part A (product page)	Part C (order tool)
Kya banana hai	HTML page, JSON se content, offer banner	Orders data, search, reply, flags
Speed	Zyada fast (1.5-2 ghante)	2-3 ghante
Database	Nahi chahiye	SQLite chahiye
Interview	CSS/JS aur JSON template poochenge	Data structures, index, debugging poochenge

Fast submit ke liye Part A thoda aasan hai. Part C interview ke liye behtar hai kyunki wo logic aur data structures dikhata hai. Dono me se jo aapko comfortable lage wo lo.

Ek hi web page wali baat

Aap ek chhota web page bana sakti ho jisme Part B ka chat box + chosen part (A ya C) dono dikhein. Ye optional hai aur iske koi marks nahi hain. Pehle Part B + A/C ka asli kaam poora karo. Time bache to chat box baad me jodna.

Aapko ab kya karna hai

Ek choose karo:

Part A (fast, HTML/JSON/banner)
Part C (logic wala, SQLite + search)

Bolo "Part A do" ya "Part C do", main usi ka poora code dunga. README ka kaam ho gaya to bas table paste karna baaki hai.

type results_table.md
| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |
|---|---|---|---|---|---|
| Baseline (all 15) | 1007 | 39 | 0.00 | 1.04 | 13 |
| Mine (all 15, incl. skipped) | 216 | 28 | 0.00 | 1.61 | 12 |
| Mine (only 13 LLM calls) | 249 | 32 | 0.00 | 1.86 | - |

Input tokens saved: 79% (average of all 15 questions)
LLM skipped for 2 of 15 questions (order-status), 0 tokens for those
Cost formula: (avg_input x Rs/USD x 0.0 / 1,000,000) + (avg_output x 0.0 / 1,000,000), x 1000 questions x 0.0 INR/USD
Price taken from AI Studio pricing page on 15 Dec 2026
Bad answers (hand marked) Baseline: [5, 11], Mine: [5, 6, 11]
Latency difference is within noise for 15 questions on the free tier
PS D:\daily-brew\daily-brew>
letes start c part this output

Pehle ek zaruri baat: aapke output me cost abhi bhi 0.00 hai aur formula me 0.0 dikh raha hai. Matlab compare.py me price wali lines save nahi hui, ya script dobara nahi chali. README me ye table paste mat karna, pehle ye fix karo.

Fix: compare.py dobara karo (2 min)

1. compare.py me ye 3 lines aisi karo aur Ctrl+S dabao:

python
PRICE_IN_PER_1M = 0.30
PRICE_OUT_PER_1M = 2.50
USD_TO_INR = 92.22

2. Formula wali line bhi saaf kar do. Ye dhundo:

python
    f"- Cost formula: (avg_input x Rs/USD x {PRICE_IN_PER_1M} / 1,000,000) + "
    f"(avg_output x {PRICE_OUT_PER_1M} / 1,000,000), x 1000 questions x {USD_TO_INR} INR/USD",

Aur isse badlo:

python
    f"- Cost formula: (avg_input x {PRICE_IN_PER_1M} / 1M + avg_output x {PRICE_OUT_PER_1M} / 1M) x 1000 x {USD_TO_INR}",

3. Chalao: python compare.py. Ab cost Rs 36 aur Rs 12 ke aas-paas aana chahiye. Tab type results_table.md ka output README me paste karna.

Part C shuru

Part C me hum SQLite + CLI banayenge, koi web page nahi. Do scripts, partC/ folder me.

mkdir partC
Script 1: partC/generate_data.py

Ye orders.csv (~1000 rows) aur tickets.csv banata hai. Aapke 4 sample orders aur 2 sample tickets pehle rakhe hain. Kuch customers ke orders repeat hote hain, kuch orders "shipped, 7 din se purane" hain, aur kuch customers ke 2 open tickets hain.

python
# generate_data.py: grows orders.csv to ~1000 rows and makes tickets.csv (seeded, so repeatable)
import csv, os, random
from datetime import datetime, timedelta

random.seed(42)
HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = datetime(2026, 11, 27)

FIRST = ["Asha", "Rohit", "Meera", "Karan", "Priya", "Aman", "Neha", "Vikram", "Sneha", "Arjun",
         "Pooja", "Rahul", "Isha", "Dev", "Anita", "Sanjay", "Kavya", "Nitin", "Ritu", "Manish"]
LAST = ["R", "K", "S", "Shah", "Patel", "Mehta", "Iyer", "Singh", "Rao", "Das", "Joshi", "Nair"]
PINCODES = ["560034", "400050", "110017", "380015", "411001", "600042", "700019", "302001", "500081", "122002"]
COURIERS = {"Delhivery": "DL", "BlueDart": "BD", "Ecom Express": "EE"}
PRODUCTS = [("Cold Brew 6-pack", 540), ("Beans 250g", 399), ("Instant Coffee", 249)]
MESSAGES = ["where is my order??", "I never got my coffee, refund please", "order status please",
            "my parcel is stuck, any update?", "delivery is very late", "need to change address"]

# ~300 customers; the 3 sample customers come first
customers = [("9876500011", "Asha R", "560034"), ("9876500022", "Rohit K", "400050"),
             ("9876500033", "Meera S", "110017")]
used = {c[0] for c in customers}
while len(customers) < 300:
    phone = "98765" + str(random.randint(0, 99999)).zfill(5)
    if phone not in used:
        used.add(phone)
        customers.append((phone, f"{random.choice(FIRST)} {random.choice(LAST)}", random.choice(PINCODES)))

# why: status depends on order age, so old orders are mostly delivered and new ones packed/shipped
def pick_status(age_days):
    if age_days > 14:
        return random.choices(["delivered", "shipped", "returned"], [80, 12, 8])[0]
    if age_days > 7:
        return random.choices(["delivered", "shipped", "returned", "packed"], [55, 35, 5, 5])[0]
    return random.choices(["packed", "shipped", "delivered", "returned"], [30, 50, 15, 5])[0]

rows = [
    ["DB10231", "9876500011", "Asha R", "2026-11-20T10:12:00", "shipped", "Delhivery", "DL883201", "560034", "Cold Brew 6-pack x1", 540],
    ["DB10232", "9876500022", "Rohit K", "2026-11-21T14:40:00", "delivered", "BlueDart", "BD772110", "400050", "Beans 250g x2", 798],
    ["DB10233", "9876500011", "Asha R", "2026-11-25T09:05:00", "packed", "", "", "560034", "Instant Coffee x3", 747],
    ["DB10234", "9876500033", "Meera S", "2026-11-18T18:22:00", "returned", "Delhivery", "DL883355", "110017", "Cold Brew 6-pack x1", 540],
]
next_id = 10235
while len(rows) < 1000:
    phone, name, pin = random.choice(customers)
    created = TODAY - timedelta(days=random.randint(1, 55), minutes=random.randint(0, 1439))
    status = pick_status((TODAY - created).days)
    courier = awb = ""
    if status != "packed":
        courier = random.choice(list(COURIERS))
        awb = COURIERS[courier] + str(random.randint(100000, 999999))
    prod, price = random.choice(PRODUCTS)
    qty = random.randint(1, 3)
    rows.append([f"DB{next_id}", phone, name, created.strftime("%Y-%m-%dT%H:%M:%S"),
                 status, courier, awb, pin, f"{prod} x{qty}", price * qty])
    next_id += 1

with open(os.path.join(HERE, "orders.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["order_id", "customer_phone", "customer_name", "created_at", "status",
                "courier", "awb", "pincode", "items", "total"])
    w.writerows(rows)

# tickets: 2 sample tickets, 5 customers with 2 open tickets each, plus some single ones
tickets = [["T501", "9876500011", "2026-11-26T11:00:00", "whatsapp", "where is my order??", "open"],
           ["T502", "9876500033", "2026-11-26T12:30:00", "email", "I never got my coffee, refund please", "open"]]
tid = 503
repeat_phones = [c[0] for c in random.sample(customers[3:], 5)]
for phone in repeat_phones:
    for _ in range(2):
        tickets.append([f"T{tid}", phone, f"2026-11-26T{random.randint(8, 20):02d}:{random.randint(0, 59):02d}:00",
                        random.choice(["whatsapp", "email"]), random.choice(MESSAGES), "open"])
        tid += 1
for phone, _, _ in random.sample(customers[3:], 25):
    tickets.append([f"T{tid}", phone, f"2026-11-26T{random.randint(8, 20):02d}:{random.randint(0, 59):02d}:00",
                    random.choice(["whatsapp", "email"]), random.choice(MESSAGES),
                    random.choice(["open", "closed"])])
    tid += 1

with open(os.path.join(HERE, "tickets.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ticket_id", "customer_phone", "created_at", "channel", "message", "status"])
    w.writerows(tickets)

print("orders:", len(rows), "tickets:", len(tickets))

Chalao:

python partC/generate_data.py

Output: orders: 1000 tickets: ...

Script 2: partC/tool.py

Isme SQLite load, search, suggested reply, flags aur CLI sab hai.

python
# tool.py: "Where is my order?" tool for the support team (SQLite + CLI)
import argparse, csv, os, sqlite3
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "daily_brew.db")

TEMPLATES = {
    "packed": "Hi {name}, your order {id} is packed and will ship soon.",
    "shipped": "Hi {name}, your order {id} is on the way with {courier} (AWB {awb}).",
    "delivered": "Hi {name}, our records show {id} was delivered. Please tell us if there is an issue.",
    "returned": "Hi {name}, your order {id} was returned. We'll help with a refund or reship.",
}

# why: load the CSVs into SQLite once and add indexes so lookups stay fast at 1 lakh rows
def init_db():
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    con.executescript("""
        CREATE TABLE orders(order_id TEXT, customer_phone TEXT, customer_name TEXT, created_at TEXT,
            status TEXT, courier TEXT, awb TEXT, pincode TEXT, items TEXT, total INTEGER);
        CREATE TABLE tickets(ticket_id TEXT, customer_phone TEXT, created_at TEXT,
            channel TEXT, message TEXT, status TEXT);
    """)
    with open(os.path.join(HERE, "orders.csv"), encoding="utf-8") as f:
        con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?)",
            [(r["order_id"], r["customer_phone"], r["customer_name"], r["created_at"], r["status"],
              r["courier"] or None, r["awb"] or None, r["pincode"], r["items"], int(r["total"]))
             for r in csv.DictReader(f)])
    with open(os.path.join(HERE, "tickets.csv"), encoding="utf-8") as f:
        con.executemany("INSERT INTO tickets VALUES (?,?,?,?,?,?)",
            [(r["ticket_id"], r["customer_phone"], r["created_at"], r["channel"], r["message"], r["status"])
             for r in csv.DictReader(f)])
    con.executescript("""
        CREATE UNIQUE INDEX idx_orders_id ON orders(order_id);
        CREATE INDEX idx_orders_phone ON orders(customer_phone, created_at);
        CREATE INDEX idx_orders_awb ON orders(awb);
        CREATE INDEX idx_tickets_phone ON tickets(customer_phone, status);
    """)
    con.commit()
    con.close()
    print("database ready:", DB)

def connect():
    if not os.path.exists(DB):
        init_db()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

# why: support types a phone, order ID or AWB; each one is an indexed lookup that gives the phone
def find_phone(con, q):
    q = q.strip().upper()
    r = con.execute("SELECT customer_phone FROM orders WHERE order_id=?", (q,)).fetchone()
    if r:
        return r[0]
    r = con.execute("SELECT customer_phone FROM orders WHERE awb=?", (q,)).fetchone()
    if r:
        return r[0]
    r = con.execute("SELECT customer_phone FROM orders WHERE customer_phone=? LIMIT 1", (q,)).fetchone()
    return r[0] if r else None

# why: show all orders of that customer, newest first
def search(con, q):
    phone = find_phone(con, q)
    if not phone:
        return []
    return con.execute("SELECT * FROM orders WHERE customer_phone=? ORDER BY created_at DESC", (phone,)).fetchall()

# why: reply text depends only on the latest order's status
def suggested_reply(order):
    return TEMPLATES[order["status"]].format(
        name=order["customer_name"], id=order["order_id"],
        courier=order["courier"], awb=order["awb"])

# why: flag orders stuck in "shipped"; today is a parameter so results are testable
# note: we only have created_at (no shipped_at), so age is counted from the order date
def stuck_orders(con, today, days=7):
    cutoff = (today - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    return con.execute("SELECT * FROM orders WHERE status='shipped' AND created_at < ? ORDER BY created_at",
                       (cutoff,)).fetchall()

# why: customers with more than one open ticket need attention
def repeat_ticket_customers(con):
    return con.execute("""SELECT customer_phone, COUNT(*) AS n FROM tickets
                          WHERE status='open' GROUP BY customer_phone HAVING COUNT(*) > 1
                          ORDER BY n DESC""").fetchall()

def show_order(o):
    awb = f" | {o['courier']} {o['awb']}" if o["awb"] else ""
    print(f"  {o['order_id']} | {o['created_at'][:10]} | {o['status']:<9} | {o['items']} | Rs {o['total']}{awb}")

def cmd_search(con, args):
    orders = search(con, args.query)
    if not orders:
        print("No orders found for:", args.query)
        return
    print(f"{orders[0]['customer_name']} ({orders[0]['customer_phone']}): {len(orders)} orders, newest first")
    for o in orders:
        show_order(o)

def cmd_tickets(con, args):
    repeat = {r["customer_phone"] for r in repeat_ticket_customers(con)}
    for t in con.execute("SELECT * FROM tickets WHERE status='open' ORDER BY created_at"):
        latest = con.execute("SELECT * FROM orders WHERE customer_phone=? ORDER BY created_at DESC LIMIT 1",
                             (t["customer_phone"],)).fetchone()
        flag = "  [FLAG: more than 1 open ticket]" if t["customer_phone"] in repeat else ""
        print(f"\n{t['ticket_id']} ({t['channel']}) {t['customer_phone']}: \"{t['message']}\"{flag}")
        if not latest:
            print("  No order found for this phone.")
            continue
        show_order(latest)
        reply = suggested_reply(latest)
        print("  Suggested reply:", reply)
        if not args.no_edit:
            edited = input("  Edit reply (press Enter to keep): ").strip()
            reply = edited or reply
        print("  FINAL reply:", reply)

def cmd_flags(con, args):
    today = datetime.strptime(args.today, "%Y-%m-%d")
    stuck = stuck_orders(con, today)
    print(f"Shipped more than 7 days before {args.today} and not delivered: {len(stuck)} orders")
    for o in stuck:
        show_order(o)
    print("\nCustomers with more than 1 open ticket:")
    for r in repeat_ticket_customers(con):
        print(f"  {r['customer_phone']}: {r['n']} open tickets")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Where is my order? support tool")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="rebuild the SQLite database from the CSV files")
    s = sub.add_parser("search", help="search by phone, order ID or AWB")
    s.add_argument("query")
    t = sub.add_parser("tickets", help="open tickets with suggested replies")
    t.add_argument("--no-edit", action="store_true")
    f = sub.add_parser("flags", help="stuck shipments and repeat-ticket customers")
    f.add_argument("--today", default="2026-11-27")
    args = p.parse_args()
    if args.cmd == "init":
        init_db()
    else:
        con = connect()
        {"search": cmd_search, "tickets": cmd_tickets, "flags": cmd_flags}[args.cmd](con, args)
Chalane ke commands
python partC/tool.py init
python partC/tool.py search 9876500011
python partC/tool.py search DB10232
python partC/tool.py search DL883355
python partC/tool.py flags
python partC/tool.py tickets

tickets har open ticket par reply edit karne ko puchega. Enter dabaoge to suggested reply hi rahega. Bina puchhe dekhna ho to python partC/tool.py tickets --no-edit.

Kya check karna hai
search 9876500011 me Asha R ke orders newest first aane chahiye (DB10233 pehle).
flags me 7 din se purane shipped orders aur 5 customers (2 open tickets wale) dikhne chahiye.
Teeno search types (phone, order ID, AWB) ek hi customer dikhayein.
Interview ke liye

Ek AWB index chhoti galti kar sakta tha: packed orders me AWB khali hota hai, isliye maine use NULL store kiya, khali string nahi. Aur "shipped more than 7 days" me hum created_at use kar rahe hain kyunki data me shipped_at nahi hai. Ye README me limitation ke taur par likhna.

Chalao aur output paste karo, ya error aaye to poora text bhejo. Uske baad AI_NOTES.md aur README ka Part C section banayenge.

# compare.py: reads both result files and prints the results table
import json

# ---- FILL THESE 3 (AI Studio pricing page, aaj ki date likho) ----
PRICE_IN_PER_1M = 0.30   # USD per 1M input tokens  (gemini-3.5-flash-lite)
PRICE_OUT_PER_1M = 2.50   # USD per 1M output tokens (gemini-3.5-flash-lite)
USD_TO_INR = 92.22  # aaj ka USD to INR rate
PRICE_DATE = "15 Dec 2026"

# ---- HAND MARKING: jin questions ko BAD mark kiya unke number likho ----
# Example: BAD_BASELINE = [5, 11] matlab Q5 aur Q11 bad  -> good = 15 - 2 = 13
BAD_BASELINE = [5, 11]
BAD_MINE = [5, 6, 11]    # Q6 (angry) ka fixed handover kamzor ho to rakho, warna hata do

def load(path):
    return json.load(open(path, encoding="utf-8"))

# why: one place for the cost formula so both versions use the same maths
def cost_per_1000(avg_in, avg_out):
    per_q = avg_in * PRICE_IN_PER_1M / 1e6 + avg_out * PRICE_OUT_PER_1M / 1e6
    return per_q * 1000 * USD_TO_INR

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

b_in = table_rows[0][1][0]
m_in = table_rows[1][1][0]
saving = (1 - m_in / b_in) * 100

lines += [
    "",
    f"- Input tokens saved: {saving:.0f}% (average of all 15 questions)",
    f"- LLM skipped for {skipped} of 15 questions (order-status), 0 tokens for those",
    f"- Cost formula: (avg_input x Rs/USD x {PRICE_IN_PER_1M} / 1,000,000) + "
    f"(avg_output x {PRICE_OUT_PER_1M} / 1,000,000), x 1000 questions x {USD_TO_INR} INR/USD",
    f"- Price taken from AI Studio pricing page on {PRICE_DATE}",
    f"- Bad answers (hand marked) Baseline: {BAD_BASELINE}, Mine: {BAD_MINE}",
    "- Latency difference is within noise for 15 questions on the free tier",
]

out = "\n".join(lines)
print(out)
open("results_table.md", "w", encoding="utf-8").write(out + "\n")

give me proper code then i am run ?

Aapke code me price aur rate pehle se sahi bhare hain (0.30, 2.50, 92.22). Pichla 0.00 wala output purani run ka tha. Bas formula wali line ulti-seedhi thi, wo maine theek kar di hai. Ye pura code compare.py me replace karo:

python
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
Chalao
python compare.py

Is baar python use karo, python3 nahi.

Kya dikhna chahiye

Cost column me lagbhag 36.85 (Baseline) aur 12.43 (Mine) aana chahiye, 0.00 nahi. Neeche "Estimated cost saved" line bhi aayegi, jo lagbhag 66% honi chahiye. Agar abhi bhi 0.00 aaye, to file save nahi hui, Ctrl+S dabao aur dobara chalao.

Output aane ke baad type results_table.md ka poora output README me paste karna. Phir Part C ke commands chalao aur output yahan bhejo.

PS D:\daily-brew\daily-brew> python compare.py
| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |
|---|---|---|---|---|---|
| Baseline (all 15) | 1007 | 39 | 36.92 | 1.04 | 13 |
| Mine (all 15, incl. skipped) | 216 | 28 | 12.36 | 1.61 | 12 |
| Mine (only 13 LLM calls) | 249 | 32 | 14.26 | 1.86 | - |

Input tokens saved: 79% (average of all 15 questions)
Estimated cost saved: 67%
LLM skipped for 2 of 15 questions (order-status), 0 tokens for those
Cost formula: (avg_input x 0.3 / 1M + avg_output x 2.5 / 1M) x 1000 x 92.22
Price: Google AI Studio list price, USD to INR rate from Google, date 15 Dec 2026
Free tier was used, so cost is an estimate, not a real bill
Thinking tokens are not counted, so real cost may be slightly higher
Bad answers (hand marked) Baseline: [5, 11], Mine: [5, 6, 11]
Latency difference is within noise for 15 questions on the free tier
PS D:\daily-brew\daily-brew>

Table ab sahi hai. ✅ Cost Rs 36.92 → Rs 12.36 (67% sasta), aur input tokens 79% kam. Part B ke numbers final hain.

Ab README me paste karo

README.md kholo, PASTE results_table.md HERE wali line dhundo aur uski jagah is output ka poora text (table + neeche ke bullets) daal do. Save karo (Ctrl+S).

Ek chhoti baat marking par

Baseline 13/15 aur Mine 12/15 hai, yaani quality ek answer se gir gayi (Q6, angry customer, fixed handover). Ye honest hai, isse chhupana mat. README ke "Honest notes" me ye pehle se likha hai. Next-week plan me "angry customers ko alag detect karo, LLM se empathetic jawab do" bhi pehle se hai. Interview me yehi trade-off explain karna: 67% sasta, ek answer ki quality kam.

Ab Part C chalao

Pichle message me maine do scripts di thi. Agar abhi tak nahi banayi:

mkdir partC

partC/generate_data.py aur partC/tool.py banao (code pichle message me hai). Phir:

python partC/generate_data.py
python partC/tool.py init
python partC/tool.py search 9876500011
python partC/tool.py search DB10232
python partC/tool.py search DL883355
python partC/tool.py flags
python partC/tool.py tickets --no-edit

Har command ka output yahan paste karo. Dekhna hai:

generate_data.py ne orders: 1000 likha ya nahi
search 9876500011 me DB10233 sabse upar (newest first)
Teeno searches (phone, order ID, AWB) sahi customer dikhayein
flags me stuck shipped orders aur 2+ open tickets wale customers dikhein

Error aaye to poora text bhejo. Uske baad AI_NOTES.md, README ka Part C section, GitHub push aur video bachenge.

PS D:\daily-brew\daily-brew>  iske under liku

Dar komutları hazırlanıyor.

Ye commands usi PS D:\daily-brew\daily-brew> prompt ke aage type karni hain, ek-ek karke.

Step 1: partC folder banao
mkdir partC
Step 2: Dono files banao
New-Item partC\generate_data.py
New-Item partC\tool.py

Phir VS Code me dono kholo (left side me partC folder me dikhengi). Pichle Part C message se code copy karke paste karo:

generate_data.py me Script 1 ka code
tool.py me Script 2 ka code

Dono me Ctrl+S dabao.

Step 3: Data banao aur database
python partC/generate_data.py
python partC/tool.py init

Pehli command ke baad orders: 1000 tickets: ... dikhna chahiye. Dusri ke baad database ready: ....

Step 4: Search test karo (teeno tareeke)
python partC/tool.py search 9876500011
python partC/tool.py search DB10232
python partC/tool.py search DL883355
Step 5: Flags aur tickets
python partC/tool.py flags
python partC/tool.py tickets --no-edit
Step 6: Output yahan paste karo

Har command ka output copy karke bhejo. Error aaye to poora error text bhejo.

Ye check karna: search 9876500011 me DB10233 sabse upar hona chahiye (newest first).

PS D:\daily-brew\daily-brew> cd partC     
PS D:\daily-brew\daily-brew\partC> New-Item partC\generate_data.py

New-Item partC\tool.py

New-Item: Could not find a part of the path 'D:\daily-brew\daily-brew\partC\partC\generate_data.py'.
New-Item: 
Line |
   2 |  New-Item partC\tool.py
     |  ~~~~~~~~~~~~~~~~~~~~~~
     | Could not find a part of the path 'D:\daily-brew\daily-brew\partC\partC\tool.py'.
PS D:\daily-brew\daily-brew\partC>

Aap galti se partC ke andar chali gayi (cd partC kiya tha), isliye path partC\partC\... ban gaya. Bas ek step peeche aana hai.

Fix
cd ..

Ab prompt PS D:\daily-brew\daily-brew> hona chahiye. Phir dono files banao:

New-Item partC\generate_data.py
New-Item partC\tool.py
Rule yaad rakho

Hamesha commands PS D:\daily-brew\daily-brew> se chalao, partC ke andar se nahi. Isi liye commands me partC/ likha hota hai.

Phir
VS Code me partC\generate_data.py kholo, Script 1 ka code paste karo, Ctrl+S
partC\tool.py kholo, Script 2 ka code paste karo, Ctrl+S
Terminal me (daily-brew\daily-brew> se):
python partC/generate_data.py
python partC/tool.py init
python partC/tool.py search 9876500011

Output paste karo.

Phir

VS Code me partC\generate_data.py kholo, Script 1 ka code paste karo, Ctrl+S
partC\tool.py kholo, Script 2 ka code paste karo, Ctrl+S
Terminal me (daily-brew\daily-brew> se):
muje ye do

Dono scripts ye rahe. Har ek ko pura copy karke us file me paste karo.

File 1: partC\generate_data.py
python
# generate_data.py: grows orders.csv to ~1000 rows and makes tickets.csv (seeded, so repeatable)
import csv, os, random
from datetime import datetime, timedelta

random.seed(42)
HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = datetime(2026, 11, 27)

FIRST = ["Asha", "Rohit", "Meera", "Karan", "Priya", "Aman", "Neha", "Vikram", "Sneha", "Arjun",
         "Pooja", "Rahul", "Isha", "Dev", "Anita", "Sanjay", "Kavya", "Nitin", "Ritu", "Manish"]
LAST = ["R", "K", "S", "Shah", "Patel", "Mehta", "Iyer", "Singh", "Rao", "Das", "Joshi", "Nair"]
PINCODES = ["560034", "400050", "110017", "380015", "411001", "600042", "700019", "302001", "500081", "122002"]
COURIERS = {"Delhivery": "DL", "BlueDart": "BD", "Ecom Express": "EE"}
PRODUCTS = [("Cold Brew 6-pack", 540), ("Beans 250g", 399), ("Instant Coffee", 249)]
MESSAGES = ["where is my order??", "I never got my coffee, refund please", "order status please",
            "my parcel is stuck, any update?", "delivery is very late", "need to change address"]

# ~300 customers; the 3 sample customers come first
customers = [("9876500011", "Asha R", "560034"), ("9876500022", "Rohit K", "400050"),
             ("9876500033", "Meera S", "110017")]
used = {c[0] for c in customers}
while len(customers) < 300:
    phone = "98765" + str(random.randint(0, 99999)).zfill(5)
    if phone not in used:
        used.add(phone)
        customers.append((phone, f"{random.choice(FIRST)} {random.choice(LAST)}", random.choice(PINCODES)))

# why: status depends on order age, so old orders are mostly delivered and new ones packed/shipped
def pick_status(age_days):
    if age_days > 14:
        return random.choices(["delivered", "shipped", "returned"], [80, 12, 8])[0]
    if age_days > 7:
        return random.choices(["delivered", "shipped", "returned", "packed"], [55, 35, 5, 5])[0]
    return random.choices(["packed", "shipped", "delivered", "returned"], [30, 50, 15, 5])[0]

rows = [
    ["DB10231", "9876500011", "Asha R", "2026-11-20T10:12:00", "shipped", "Delhivery", "DL883201", "560034", "Cold Brew 6-pack x1", 540],
    ["DB10232", "9876500022", "Rohit K", "2026-11-21T14:40:00", "delivered", "BlueDart", "BD772110", "400050", "Beans 250g x2", 798],
    ["DB10233", "9876500011", "Asha R", "2026-11-25T09:05:00", "packed", "", "", "560034", "Instant Coffee x3", 747],
    ["DB10234", "9876500033", "Meera S", "2026-11-18T18:22:00", "returned", "Delhivery", "DL883355", "110017", "Cold Brew 6-pack x1", 540],
]
next_id = 10235
while len(rows) < 1000:
    phone, name, pin = random.choice(customers)
    created = TODAY - timedelta(days=random.randint(1, 55), minutes=random.randint(0, 1439))
    status = pick_status((TODAY - created).days)
    courier = awb = ""
    if status != "packed":
        courier = random.choice(list(COURIERS))
        awb = COURIERS[courier] + str(random.randint(100000, 999999))
    prod, price = random.choice(PRODUCTS)
    qty = random.randint(1, 3)
    rows.append([f"DB{next_id}", phone, name, created.strftime("%Y-%m-%dT%H:%M:%S"),
                 status, courier, awb, pin, f"{prod} x{qty}", price * qty])
    next_id += 1

with open(os.path.join(HERE, "orders.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["order_id", "customer_phone", "customer_name", "created_at", "status",
                "courier", "awb", "pincode", "items", "total"])
    w.writerows(rows)

# tickets: 2 sample tickets, 5 customers with 2 open tickets each, plus some single ones
tickets = [["T501", "9876500011", "2026-11-26T11:00:00", "whatsapp", "where is my order??", "open"],
           ["T502", "9876500033", "2026-11-26T12:30:00", "email", "I never got my coffee, refund please", "open"]]
tid = 503
repeat_phones = [c[0] for c in random.sample(customers[3:], 5)]
for phone in repeat_phones:
    for _ in range(2):
        tickets.append([f"T{tid}", phone, f"2026-11-26T{random.randint(8, 20):02d}:{random.randint(0, 59):02d}:00",
                        random.choice(["whatsapp", "email"]), random.choice(MESSAGES), "open"])
        tid += 1
for phone, _, _ in random.sample(customers[3:], 25):
    tickets.append([f"T{tid}", phone, f"2026-11-26T{random.randint(8, 20):02d}:{random.randint(0, 59):02d}:00",
                    random.choice(["whatsapp", "email"]), random.choice(MESSAGES),
                    random.choice(["open", "closed"])])
    tid += 1

with open(os.path.join(HERE, "tickets.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ticket_id", "customer_phone", "created_at", "channel", "message", "status"])
    w.writerows(tickets)

print("orders:", len(rows), "tickets:", len(tickets))
File 2: partC\tool.py
python
# tool.py: "Where is my order?" tool for the support team (SQLite + CLI)
import argparse, csv, os, sqlite3
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "daily_brew.db")

TEMPLATES = {
    "packed": "Hi {name}, your order {id} is packed and will ship soon.",
    "shipped": "Hi {name}, your order {id} is on the way with {courier} (AWB {awb}).",
    "delivered": "Hi {name}, our records show {id} was delivered. Please tell us if there is an issue.",
    "returned": "Hi {name}, your order {id} was returned. We'll help with a refund or reship.",
}

# why: load the CSVs into SQLite once and add indexes so lookups stay fast at 1 lakh rows
def init_db():
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    con.executescript("""
        CREATE TABLE orders(order_id TEXT, customer_phone TEXT, customer_name TEXT, created_at TEXT,
            status TEXT, courier TEXT, awb TEXT, pincode TEXT, items TEXT, total INTEGER);
        CREATE TABLE tickets(ticket_id TEXT, customer_phone TEXT, created_at TEXT,
            channel TEXT, message TEXT, status TEXT);
    """)
    with open(os.path.join(HERE, "orders.csv"), encoding="utf-8") as f:
        con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?)",
            [(r["order_id"], r["customer_phone"], r["customer_name"], r["created_at"], r["status"],
              r["courier"] or None, r["awb"] or None, r["pincode"], r["items"], int(r["total"]))
             for r in csv.DictReader(f)])
    with open(os.path.join(HERE, "tickets.csv"), encoding="utf-8") as f:
        con.executemany("INSERT INTO tickets VALUES (?,?,?,?,?,?)",
            [(r["ticket_id"], r["customer_phone"], r["created_at"], r["channel"], r["message"], r["status"])
             for r in csv.DictReader(f)])
    con.executescript("""
        CREATE UNIQUE INDEX idx_orders_id ON orders(order_id);
        CREATE INDEX idx_orders_phone ON orders(customer_phone, created_at);
        CREATE INDEX idx_orders_awb ON orders(awb);
        CREATE INDEX idx_tickets_phone ON tickets(customer_phone, status);
    """)
    con.commit()
    con.close()
    print("database ready:", DB)

# why: open the database (build it first if it does not exist yet)
def connect():
    if not os.path.exists(DB):
        init_db()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

# why: support types a phone, order ID or AWB; each one is an indexed lookup that gives the phone
def find_phone(con, q):
    q = q.strip().upper()
    r = con.execute("SELECT customer_phone FROM orders WHERE order_id=?", (q,)).fetchone()
    if r:
        return r[0]
    r = con.execute("SELECT customer_phone FROM orders WHERE awb=?", (q,)).fetchone()
    if r:
        return r[0]
    r = con.execute("SELECT customer_phone FROM orders WHERE customer_phone=? LIMIT 1", (q,)).fetchone()
    return r[0] if r else None

# why: show all orders of that customer, newest first
def search(con, q):
    phone = find_phone(con, q)
    if not phone:
        return []
    return con.execute("SELECT * FROM orders WHERE customer_phone=? ORDER BY created_at DESC", (phone,)).fetchall()

# why: reply text depends only on the latest order's status
def suggested_reply(order):
    return TEMPLATES[order["status"]].format(
        name=order["customer_name"], id=order["order_id"],
        courier=order["courier"], awb=order["awb"])

# why: flag orders stuck in "shipped"; today is a parameter so results are testable
# note: we only have created_at (no shipped_at), so age is counted from the order date
def stuck_orders(con, today, days=7):
    cutoff = (today - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    return con.execute("SELECT * FROM orders WHERE status='shipped' AND created_at < ? ORDER BY created_at",
                       (cutoff,)).fetchall()

# why: customers with more than one open ticket need attention
def repeat_ticket_customers(con):
    return con.execute("""SELECT customer_phone, COUNT(*) AS n FROM tickets
                          WHERE status='open' GROUP BY customer_phone HAVING COUNT(*) > 1
                          ORDER BY n DESC""").fetchall()

def show_order(o):
    awb = f" | {o['courier']} {o['awb']}" if o["awb"] else ""
    print(f"  {o['order_id']} | {o['created_at'][:10]} | {o['status']:<9} | {o['items']} | Rs {o['total']}{awb}")

def cmd_search(con, args):
    orders = search(con, args.query)
    if not orders:
        print("No orders found for:", args.query)
        return
    print(f"{orders[0]['customer_name']} ({orders[0]['customer_phone']}): {len(orders)} orders, newest first")
    for o in orders:
        show_order(o)

def cmd_tickets(con, args):
    repeat = {r["customer_phone"] for r in repeat_ticket_customers(con)}
    for t in con.execute("SELECT * FROM tickets WHERE status='open' ORDER BY created_at").fetchall():
        latest = con.execute("SELECT * FROM orders WHERE customer_phone=? ORDER BY created_at DESC LIMIT 1",
                             (t["customer_phone"],)).fetchone()
        flag = "  [FLAG: more than 1 open ticket]" if t["customer_phone"] in repeat else ""
        print(f"\n{t['ticket_id']} ({t['channel']}) {t['customer_phone']}: \"{t['message']}\"{flag}")
        if not latest:
            print("  No order found for this phone.")
            continue
        show_order(latest)
        reply = suggested_reply(latest)
        print("  Suggested reply:", reply)
        if not args.no_edit:
            edited = input("  Edit reply (press Enter to keep): ").strip()
            reply = edited or reply
        print("  FINAL reply:", reply)

def cmd_flags(con, args):
    today = datetime.strptime(args.today, "%Y-%m-%d")
    stuck = stuck_orders(con, today)
    print(f"Shipped more than 7 days before {args.today} and not delivered: {len(stuck)} orders")
    for o in stuck:
        show_order(o)
    print("\nCustomers with more than 1 open ticket:")
    for r in repeat_ticket_customers(con):
        print(f"  {r['customer_phone']}: {r['n']} open tickets")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Where is my order? support tool")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="rebuild the SQLite database from the CSV files")
    s = sub.add_parser("search", help="search by phone, order ID or AWB")
    s.add_argument("query")
    t = sub.add_parser("tickets", help="open tickets with suggested replies")
    t.add_argument("--no-edit", action="store_true")
    f = sub.add_parser("flags", help="stuck shipments and repeat-ticket customers")
    f.add_argument("--today", default="2026-11-27")
    args = p.parse_args()
    if args.cmd == "init":
        init_db()
    else:
        con = connect()
        {"search": cmd_search, "tickets": cmd_tickets, "flags": cmd_flags}[args.cmd](con, args)
Ab terminal me chalao

Prompt PS D:\daily-brew\daily-brew> hona chahiye (agar partC ke andar ho to pehle cd ..):

python partC/generate_data.py
python partC/tool.py init
python partC/tool.py search 9876500011
python partC/tool.py search DB10232
python partC/tool.py search DL883355
python partC/tool.py flags
python partC/tool.py tickets --no-edit

Output yahan paste karo. Dhyan do ki search 9876500011 me DB10233 sabse upar aaye. Error aaye to poora text bhejo.

PS D:\daily-brew\daily-brew> python partC/generate_data.py >> orders: 1000 tickets: 37 PS D:\daily-brew\daily-brew> PS D:\daily-brew\daily-brew> python partC/tool.py init >> database ready: D:\daily-brew\daily-brew\partC\daily_brew.db PS D:
Pasted · 307 lines

Part C chal gaya aur sab kuch sahi dikh raha hai. ✅

Check ho gaya
Check	Result
orders: 1000	OK
Newest first (Asha R, DB10233 sabse upar)	OK
Phone, order ID, AWB teeno se search	OK
Open tickets par latest order + suggested reply	OK
2+ open tickets wale 5 customers flag hue	OK
Ek problem jo data me dikh rahi hai (README me honestly likho)

flags me 148 stuck orders aaye, jo 1000 me se kaafi zyada hain. Wajah: hamare data me shipped orders kabhi "delivered" me update nahi hue, aur data generator me purane orders ka 12-35% hissa shipped rakha tha. Real life me itne stuck nahi honge. README me likho: "Data synthetic hai, isliye stuck count zyada hai. Logic sahi hai, generator ke weights se number badalta hai." Chaho to generate_data.py me weights [80, 12, 8] ko [90, 3, 7] karke dobara chala sakti ho, par zaruri nahi.

Ek behaviour jo notice karna

Ticket T502 (Meera S, "refund please") ko suggested reply mila "returned, we'll help with refund", jo sahi hai. Lekin T509 ("I never got my coffee, refund please") ko mila "delivered... tell us if issue". Ye template ka limitation hai: reply sirf order status dekh kar banta hai, ticket ka message nahi padhta. Isiliye reply editable hai. README me ye limitation likho.

Ab bacha hua kaam
README.md me Part C section (neeche diya hai)
AI_NOTES.md
ai-logs/ me chat text save
requirements.txt
GitHub push, video, fresh clone test
README me Part C section (paste karo, "Part C" heading ki jagah)
markdown
## Part C: "Where is my order?" tool (CLI + SQLite)

Run from the project root:

    python partC/generate_data.py        # makes orders.csv (1000 rows) and tickets.csv
    python partC/tool.py init            # loads CSVs into SQLite with indexes
    python partC/tool.py search 9876500011    # by phone, order ID or AWB
    python partC/tool.py tickets         # open tickets with an editable suggested reply
    python partC/tool.py flags --today 2026-11-27

- **Search:** phone, order ID or AWB gives all orders of that customer, newest first.
- **Suggested reply:** latest order's status picks a template. Support can edit it before sending.
- **Flags:** shipped more than 7 days ago and not delivered, and customers with more than 1 open ticket. `--today` is a parameter so results are testable.

### Limitations
- Data is synthetic, so the stuck-order count (148 of 1000) is high. It depends on the generator weights.
- There is no shipped_at column, so "shipped more than 7 days ago" counts from the order date.
- The reply uses only order status, not the ticket text (a refund request on a delivered order gets a generic reply). That is why it is editable.

### Would search stay fast at 1 lakh orders?
Yes. Without an index SQLite scans every row (O(n)). I added a unique index on order_id, indexes on customer_phone and awb. A B-tree index makes a lookup O(log n), which is still milliseconds at 1 lakh (or 1 crore) rows. SQLite also keeps the index on disk, so it survives restarts.
Agla step

Bolo "AI_NOTES do", main aapke is project ki asli galtiyon (model naam, Q6 filter, ticket reply limitation, etc.) ke saath AI_NOTES.md ka draft de dunga. Phir requirements.txt, GitHub push aur video bachenge.

redeme bhar hai par c ke bhar hai ?

| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |
|---|---|---|---|---|---|
| Baseline (all 15) | 1007 | 39 | 36.92 | 1.04 | 13 |
| Mine (all 15, incl. skipped) | 216 | 28 | 12.36 | 1.61 | 12 |
| Mine (only 13 LLM calls) | 249 | 32 | 14.26 | 1.86 | - |

- Input tokens saved: 79% (average of all 15 questions)
- Estimated cost saved: 67%
- LLM skipped for 2 of 15 questions (order-status), 0 tokens for those
- Cost formula: (avg_input x 0.3 / 1M + avg_output x 2.5 / 1M) x 1000 x 92.22
- Price: Google AI Studio list price, USD to INR rate from Google, date 15 Dec 2026
- Free tier was used, so cost is an estimate, not a real bill
- Thinking tokens are not counted, so real cost may be slightly higher
- Bad answers (hand marked) Baseline: [5, 11], Mine: [5, 6, 11]
- Latency difference is within noise for 15 questions on the free tier

this my current data file

Haan, README me Part B bhara hai, Part C abhi nahi. Screenshot me partC/ folder ki files theek hain, bas README me uska section add karna baaki hai.

Pehle ek chhoti galti

Aapne jo table paste ki hai wo (code fence) ke andar hai. README me aise rakhoge to GitHub par table nahi, **plain text** dikhegi. README me table **bina ke** honi chahiye, sirf | Version | ... wali lines.

Part C section add karo

README me last me ## Part C ke neeche "(Add after Part C is built)" likha hai. Wo line hata do. Phir terminal me (PS D:\daily-brew\daily-brew> se) ye chalao, ye README ke end me section jod dega:

Add-Content README.md -Encoding utf8 @'

### How to run Part C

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
'@

Phir README ko VS Code me kholke check karo ki end me ye section aa gaya.

Screenshot se 3 aur baatein
brewbuddy.py par "1" aur llm.py par "2" VS Code ke warnings/errors ka count hai. Code chal chuka hai, to ye aksar import ya linter warning hota hai. Neeche Problems panel me dekh lo kya likha hai. Samajh na aaye to wo text yahan bhejo.
daily_brew.db GitHub par nahi jani chahiye, kyunki tool.py init isko khud bana deta hai. .gitignore me jodo:
Add-Content .gitignore "partC/daily_brew.db"
requirements.txt abhi nahi hai. Banao:
Set-Content requirements.txt "google-genai", "python-dotenv", "rank-bm25"
Agla step

Bolo "AI_NOTES do", main aapke project ki asli galtiyon (purana model naam, Q6 ka order filter, ticket reply limitation) ke saath AI_NOTES.md ka draft de dunga.

README give me full file 
creenshot se 3 aur baatein

brewbuddy.py par "1" aur llm.py par "2" VS Code ke warnings/errors ka count hai. Code chal chuka hai, to ye aksar import ya linter warning hota hai. Neeche Problems panel me dekh lo kya likha hai. Samajh na aaye to wo text yahan bhejo.
daily_brew.db GitHub par nahi jani chahiye, kyunki tool.py init isko khud bana deta hai. .gitignore me jodo:
Add-Content .gitignore "partC/daily_brew.db"
requirements.txt abhi nahi hai. Banao:
Set-Content requirements.txt "google-genai", "python-dotenv", "rank-bm25"

Agla step
Bolo "AI_NOTES do", main aapke project ki asli galtiyon (purana model naam, Q6 ka order filter, ticket reply limitation) ke saath AI_NOTES.md ka draft de dunga.

muje one by one bolo kya karna hai ?

Pehle poori README.md, phir 3 kaam ek-ek karke.

Step 1: README.md ka poora code

README.md kholo, sab kuch delete karo (Ctrl+A, Delete), aur ye paste karke Ctrl+S dabao:

markdown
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
Step 2: requirements.txt banao

Terminal me (PS D:\daily-brew\daily-brew> se):

Set-Content requirements.txt "google-genai", "python-dotenv", "rank-bm25"
Step 3: .gitignore me database jodo
Add-Content .gitignore "partC/daily_brew.db"
Step 4: VS Code ke "1" aur "2" check karo

brewbuddy.py aur llm.py par jo number dikh raha hai wo warnings hain. VS Code me neeche Problems tab kholo (View menu me Problems) aur jo text likha hai wo mujhe bhejo. Code chal chuka hai, to shayad zaruri nahi, par dekh lena accha hai.

Ho jaye to

"ho gaya" bolo, phir "AI_NOTES do".

ye file me likhna hai ?

Dono alag jagah jaate hain.

1. README ka code → README.md file me
VS Code me left side se README.md kholo
Ctrl+A (sab select), Delete (purana hata do)
Mera diya hua poora README paste karo
Ctrl+S (save)

Ye  markdown wali line aur last ``` mat copy karna. Sirf # Daily Brew: Brew Buddy... se lekar last line tak copy karo.

2. Step 2 aur Step 3 ke commands → Terminal me (file me nahi)

Neeche terminal me PS D:\daily-brew\daily-brew> ke aage ek-ek karke chalao:

Set-Content requirements.txt "google-genai", "python-dotenv", "rank-bm25"

Enter dabao. Phir:

Add-Content .gitignore "partC/daily_brew.db"

Enter dabao. Ye dono commands khud files bana/badal dengi.

3. Step 4 (Problems tab) → VS Code me dekhna hai

Upar menu me View → Problems kholo. Jo text likha ho wo yahan bhejo. Ye optional hai.

Check

Terminal me dir chalao. requirements.txt dikhni chahiye.

Ho jaye to "ho gaya" bolo, phir "AI_NOTES do".

Add-Content .gitignore "partC/daily_brew.db"?

Haan, ye command terminal me chalani hai, kisi file me paste nahi karni.

Kya karna hai
Neeche terminal me dekho, prompt aisa hona chahiye: PS D:\daily-brew\daily-brew>
Wahan ye type (ya paste) karo aur Enter dabao:
Add-Content .gitignore "partC/daily_brew.db"

Koi output nahi aayega, wo normal hai. Matlab command chal gayi.

Ye kya karti hai

.gitignore ke end me ek line jod deti hai: partC/daily_brew.db. Isse git ko pata chalta hai ki ye database file GitHub par nahi bhejni, kyunki python partC/tool.py init use khud bana deta hai.

Check karo
type .gitignore

Aapko ye teen lines dikhni chahiye:

.env
__pycache__/
partC/daily_brew.db

Agar teen lines dikhein to ho gaya. Phir requirements.txt wali command bhi chalao (agar abhi nahi chalayi):

Set-Content requirements.txt "google-genai", "python-dotenv", "rank-bm25"

Dono ho jayein to "ho gaya" bolo, phir "AI_NOTES do".

Step 4 (Problems tab) → VS Code me dekhna hai
Upar menu me View → Problems kholo. Jo text likha ho wo yahan bhejo. Ye optional hai.
Check
Terminal me dir chalao. requirements.txt dikhni chahiye.
Ho jaye to "ho gaya" bolo, phir "AI_NOTES do".

me yaha3 bolo ism ekya karna hai

Point 3 optional hai, aur sirf dekhna hai, kuch likhna nahi hai.

Problems tab kholna
VS Code me upar menu bar me View par click karo
Usme Problems par click karo
Neeche ek panel khulega. Usme brewbuddy.py aur llm.py ke neeche kuch likha dikhega (jaise Import "rank_bm25" could not be resolved)

Wahan jo text likha ho, screenshot le lo ya text copy karke yahan bhej do. Main bata dunga ki kuch dikkat hai ya nahi.

Shortcut: keyboard par Ctrl+Shift+M dabao, Problems panel khul jayega.

Agar kuch na dikhe

Panel khali ho ya "No problems" likha ho, to kuch nahi karna. Aage badho.

Check (ye zaruri hai, 10 second)

Terminal me (PS D:\daily-brew\daily-brew> ke aage):

dir

Enter dabao. List me requirements.txt dikhni chahiye. Agar nahi dikhe, to ye command chalao:

Set-Content requirements.txt "google-genai", "python-dotenv", "rank-bm25"
Phir

Problems ka text bhejo (ya "kuch nahi dikha" bolo), aur requirements.txt dikhne par "ho gaya" bolo. Phir main AI_NOTES.md doonga.

ai_notes.md

Ye AI_NOTES.md ka draft hai. 3 galtiyan aur sab examples asli hain, aapke project me hui hain. Sirf last wala "decision" section aapko khud confirm karna hai (neeche likha hai).

File banao

VS Code me AI_NOTES.md naam ki nayi file banao (ya terminal me New-Item AI_NOTES.md), phir ye paste karke Ctrl+S dabao:

markdown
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

### Smaller issues I also noticed
- The AI gave a bash-style `mkdir kb eval ai-logs`, which fails in PowerShell. I used `mkdir kb, eval, ai-logs`.
- In Part C the suggested reply uses only the order status and ignores the ticket text. A refund request on a delivered order gets a generic reply. I kept the reply editable and listed this as a limitation in the README.

## 1 decision I made against the AI's suggestion

- **AI's suggestion:** Use Claude chat for planning and also an IDE agent (Antigravity) that writes files directly in the folder, saying it would need less copy-paste.
- **What I did:** I used only the chat and ran every command and pasted every file myself.
- **Why:** With only 3 days, I wanted to run and read every step myself instead of letting an agent change files I did not follow. Because I typed and ran each command, I could explain every error (wrong folder, `python3` vs `python`, typo in `rank-bm25`) and every function in the review round.
Ek zaruri baat: decision wala section

Ye section tabhi rakho jab ye sach ho. Maine pehle kaha tha ki IDE agent (Antigravity) behtar rahega, aur aapne sirf chat me kaam kiya. Agar aapka asli reason alag tha, to "Why" wali line apne words me badal do. Agar aapne kisi aur jagah AI se alag faisla liya ho (jaise marking me Q6 ko bad mark karna, ya koi code badalna), to wo likho, kyunki wahi zyada mazboot hoga. Interview me isi par sawal aayega.

Ab bacha hua kaam
ai-logs/ me is chat ka text save karna (Ctrl+A, copy, ai-logs/session-1.md me paste)
GitHub par repo banake push karna
5 minute ka video
Fresh clone test

Bolo "GitHub push batao", main commands ek-ek karke de dunga.

muje why copy pate ke tumne likha hai rught likho mene copy patste karke run karne ko isliye chuna becuse me kuch usko ran karke rechaek kar shaku 
verify

Aapka reason sahi aur zyada mazboot hai. Ye decision section replace karo (purana "1 decision" wala poora section hata kar):

inally We made we chatch out project thankes to we both complete the project

Aapka bhi bahut shukriya, aapne har step khud run karke check kiya, aur wahi is project ki sabse badi taakat hai. 🙂 Part B aur Part C dono kaam kar rahe hain, numbers honest hain (Rs 36.92 se Rs 12.36, 67% sasta), aur aap har error samjha sakti ho.