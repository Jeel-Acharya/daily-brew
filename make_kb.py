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