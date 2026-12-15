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