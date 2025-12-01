import json, re
from pathlib import Path

DB_PATH = "data/menu.json"
OUTPUT_PATH = "output/answer.txt"

def load_db():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(db):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

QUERIES = [
    "có những món nào trong menu?",
    "có trà sữa không?",
    "trà sữa giá bao nhiêu?",
    "tôi đã đặt những món gì?",
    "thêm 1 ly trà sữa vào đơn.",
    "tôi đã đặt những món gì?",
    "thêm 1 ly trà sữa vào đơn.",
    "tôi đã đặt những món gì?",
    "muốn hủy trà sữa trong đơn hàng",
    "muốn hủy trà sữa trong đơn hàng",
    "hello world"
]

COMMON_ITEMS = ["phở bò","phở gà","cơm gà","gà rán","trà sữa","nước cam","bún bò","cơm","phở","bún","cháo","cà phê","sinh tố xoài","sinh tố dâu","sinh tố cam"]

def normalize_text(s):
    s = s.lower()
    s = re.sub(r'[\,\.\!\?]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def tokenize(s):
    return [t for t in re.split(r"\s+", s) if t]

def intent_from_patterns(raw):
    r = normalize_text(raw)
    if re.search(r'\b(tôi|mình|tui|tớ)\b.*\b(đã|vừa)\b.*\bđặt\b', r):
        return "order_status"
    if re.search(r'\b(hủy|huỷ)\b', r):
        return "cancel"
    if re.search(r'^\s*có\b', r) and re.search(r'\bkhông\s*$', r):
        return "availability"
    if re.search(r'\b(có những món nào|những món)\b', r):
        return "list_menu"
    if re.search(r'\b(giá|bao nhiêu)\b', r):
        return "ask_price"
    if re.search(r'\b(thêm)\b', r):
        return "add_item"
    if re.search(r'\b(đặt|muốn đặt|muốn)\b', r):
        return "order"
    return "unknown"

def extract_item(raw, tokens, intent):
    r = normalize_text(raw)
    if intent == "availability":
        m = re.search(r'có\s+(?:món\s+)?(.+?)\s+không\s*$', r)
        if m:
            cand = m.group(1).strip()
            cand = re.sub(r'\b(nhé|ạ|giúp|giùm)\b', '', cand).strip()
            for it in COMMON_ITEMS:
                if cand == it or cand.startswith(it) or it.startswith(cand):
                    return it
            return cand
    for it in COMMON_ITEMS:
        if it in r:
            return it
    toks = tokens
    for i in range(len(toks)-1):
        cand = toks[i] + " " + toks[i+1]
        if cand in COMMON_ITEMS:
            return cand
    m2 = re.search(r'\b(hủy|huỷ)\b\s*(?:\d+\s*)?(.+)', r)
    if m2:
        cand = m2.group(2).strip()
        cand = re.sub(r'\b(trong đơn hàng|trong đơn)\b', '', cand).strip()
        for it in COMMON_ITEMS:
            if cand.startswith(it) or it.startswith(cand) or cand == it:
                return it
        return cand
    return None

def extract_quantity(tokens):
    NUM_MAP = {
        "1":1,"2":2,"3":3,"4":4,"5":5,"6":6,"7":7,"8":8,"9":9,"10":10,
        "một":1,"hai":2,"ba":3,"bốn":4,"năm":5,"sáu":6,"bảy":7,"tám":8,"chín":9,"mười":10,"ít":1
    }
    for i,t in enumerate(tokens):
        if t in NUM_MAP:
            prev_tok = tokens[i-1] if i-1>=0 else ""
            next_tok = tokens[i+1] if i+1<len(tokens) else ""
            if prev_tok in ("giao","lúc","trước") or next_tok in ("giờ",":"):
                continue
            return NUM_MAP[t]
        if re.fullmatch(r'\d+', t):
            prev_tok = tokens[i-1] if i-1>=0 else ""
            next_tok = tokens[i+1] if i+1<len(tokens) else ""
            if prev_tok in ("giao","lúc","trước") or next_tok in ("giờ",":"):
                continue
            return int(t)
    return None

def parse_query(raw):
    r = normalize_text(raw)
    tokens = tokenize(r)
    intent = intent_from_patterns(raw)
    item = extract_item(raw, tokens, intent)
    qty = extract_quantity(tokens)
    sem = {"raw": raw, "intent": intent, "item": item, "quantity": qty}
    return sem

def find_item_in_db(db, name):
    if not name:
        return None
    for it in db.get("menu", []):
        if it["name"].lower() == name.lower():
            return it
    return None

def find_order_entry(db, name):
    if not name:
        return None
    for entry in db.get("orders", []):
        if entry["name"].lower() == name.lower():
            return entry
    return None

def handle_list_menu(db):
    return "Menu hiện có: " + ", ".join([x["name"] for x in db["menu"]])

def handle_ask_price(db, sem):
    it = find_item_in_db(db, sem.get("item"))
    if not it:
        return f"Không tìm thấy món '{sem.get('item')}'."
    return f"Giá của {it['name']} là {it['price']} VND."

def handle_availability(db, sem):
    it = find_item_in_db(db, sem.get("item"))
    if it:
        return f"Có, món {it['name']} có trong menu."
    else:
        return f"Không, menu không có món {sem.get('item')}."

def handle_order_status(db):
    orders = db.get("orders", [])
    if not orders:
        return "Bạn chưa đặt món nào."
    lines = [f"- {o['qty']} x {o['name']}" for o in orders]
    return "Bạn đã đặt:\n" + "\n".join(lines)

def merge_or_add_order(db, name, qty):
    db.setdefault("orders", [])
    existing = find_order_entry(db, name)
    if existing:
        existing["qty"] = existing.get("qty", 0) + qty
    else:
        db["orders"].append({"name": name, "qty": qty})
    save_db(db)

def handle_cancel(db, sem):
    name = sem.get("item")
    if not name:
        return "Không rõ món cần hủy."
    order_entry = find_order_entry(db, name)
    if not order_entry:
        return f"Bạn không có {name} trong đơn."
    qty_cancel = sem.get("quantity")
    if qty_cancel is None:
        db["orders"] = [e for e in db.get("orders", []) if e["name"].lower() != name.lower()]
        save_db(db)
        return f"Đã huỷ toàn bộ {name} khỏi đơn."
    else:
        if qty_cancel >= order_entry.get("qty", 0):
            db["orders"] = [e for e in db.get("orders", []) if e["name"].lower() != name.lower()]
            save_db(db)
            return f"Đã huỷ {order_entry.get('qty',0)} x {name} (toàn bộ)."
        else:
            order_entry["qty"] = order_entry.get("qty",0) - qty_cancel
            save_db(db)
            return f"Đã huỷ {qty_cancel} x {name}. Còn {order_entry['qty']} x {name} trong đơn."

def handle_add_item(db, sem):
    it = find_item_in_db(db, sem.get("item"))
    if not it:
        return f"Không tìm thấy món '{sem.get('item')}'."
    qty = sem.get("quantity") or 1
    merge_or_add_order(db, it["name"], qty)
    return f"Đã thêm {qty} x {it['name']} vào đơn."

def handle_order(db, sem):
    it = find_item_in_db(db, sem.get("item"))
    if not it:
        return f"Menu không có món '{sem.get('item')}'."
    qty = sem.get("quantity") or 1
    merge_or_add_order(db, it["name"], qty)
    return f"Đã đặt {qty} x {it['name']}."

def answer_query(sem):
    db = load_db()
    intent = sem.get("intent")
    if intent == "list_menu":
        return handle_list_menu(db)
    if intent == "ask_price":
        return handle_ask_price(db, sem)
    if intent == "availability":
        return handle_availability(db, sem)
    if intent == "order_status":
        return handle_order_status(db)
    if intent == "add_item":
        return handle_add_item(db, sem)
    if intent == "order":
        return handle_order(db, sem)
    if intent == "cancel":
        return handle_cancel(db, sem)
    return "Tôi chưa hiểu yêu cầu này."

def main():
    answers = []
    for q in QUERIES:
        sem = parse_query(q)
        ans = answer_query(sem)
        answers.append(f"Q: {q}\nA: {ans}\n")
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(answers))
    print(f"Results have been written to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
