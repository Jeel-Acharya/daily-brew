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