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