import os
import re
from pathlib import Path

OUTPUT_PATH = "output/ll.txt"

QUERIES = [
    "tôi muốn đặt hai nước cam size lớn giao lúc 7 giờ 30 tại công ty",
    "mình muốn hủy trà sữa trong đơn hàng",
    "cà phê còn không",
    "cần hủy sinh tố xoài trong đơn hàng",
    "muốn hủy phở bò trong đơn hàng"
]

NUM_MAP = {
    "1":1,"2":2,"3":3,"4":4,"5":5,"6":6,"7":7,"8":8,"9":9,"10":10,
    "một":1,"hai":2,"ba":3,"bốn":4,"năm":5,"sáu":6,"bảy":7,"tám":8,"chín":9,"mười":10
}

FOOD_KEYWORDS = ["phở","bún","cơm","cháo","mì"]
MEAT_KEYWORDS = ["bò","gà"]
COMMON_ITEMS = ["phở bò","phở gà","gà rán","trà sữa","nước cam","sinh tố xoài","cà phê","phở","bún","cơm","cháo"]

def detect_intent(tokens, raw):
    if "hủy" in tokens:
        return "cancel"
    if "thêm" in tokens:
        return "add"
    if "đặt" in tokens or "muốn" in tokens:
        return "order"
    if "giá" in tokens or "bao nhiêu" in raw:
        return "ask_price"
    if "những" in tokens and "món" in tokens:
        return "list_menu"
    if "đã" in tokens and "đặt" in tokens:
        return "order_status"
    if "có" in tokens and "không" in tokens:
        return "yesno_query"
    if "còn" in tokens and "không" in tokens:
        return "availability_query"
    if "giao" in tokens and ("lúc" in tokens or "trước" in tokens):
        return "delivery_time_query"
    return "unknown"

def extract_quantity(tokens):
    for i, t in enumerate(tokens):
        if t in NUM_MAP or re.fullmatch(r'\d+', t):
            prev_tok = tokens[i-1] if i-1 >= 0 else ""
            next_tok = tokens[i+1] if i+1 < len(tokens) else ""
            if next_tok == ":" or next_tok == "giờ" or prev_tok in ("giao","lúc","trước"):
                continue
            if next_tok == "phần" or prev_tok == "phần":
                return NUM_MAP.get(t, int(t) if re.fullmatch(r'\d+', t) else None)
            return NUM_MAP.get(t, int(t) if re.fullmatch(r'\d+', t) else None)
    if "ít" in tokens: return 1
    return None

def extract_item(tokens):
    joined = " ".join(tokens)
    for it in COMMON_ITEMS:
        if it in joined:
            return it
    for i, t in enumerate(tokens[:-1]):
        if t in FOOD_KEYWORDS and tokens[i+1] in MEAT_KEYWORDS:
            return f"{t} {tokens[i+1]}"
    for i in range(len(tokens)-1):
        cand = tokens[i] + " " + tokens[i+1]
        if cand in COMMON_ITEMS:
            return cand
    for t in tokens:
        if t in FOOD_KEYWORDS + ["trà","nước","sinh","cà","phê","gà","bò"]:
            idx = tokens.index(t)
            if idx+1 < len(tokens):
                return t + " " + tokens[idx+1]
            return t
    return None

def extract_detail(tokens):
    joined = " ".join(tokens)
    fragments = ["ít cay","vừa cay","rất cay","size lớn","size nhỏ","ly to","ly vừa",
                 "ít đường","nhiều đá","ít đá","không đường"]
    for f in fragments:
        if f in joined:
            return f
    return None

def extract_time(raw):
    m = re.search(r'giao\s*(?:lúc|trước)?\s*(\d{1,2})\s*(?:[:]|giờ|)\s*(\d{1,2})?', raw)
    if m:
        h = int(m.group(1))
        mm = m.group(2)
        mm = int(mm) if mm else 0
        return f"{h:02d}:{mm:02d}"
    return None

def extract_address(tokens):
    if "tại" in tokens:
        idx = tokens.index("tại")
        addr = tokens[idx:idx+3]
        return " ".join(addr)
    return None

def extract_order_ref(raw):
    if "trong đơn hàng" in raw:
        return "trong đơn hàng"
    if "trong đơn" in raw:
        return "trong đơn"
    return None

def extract_add_note(raw):
    if "vào đơn nhé" in raw:
        return "vào đơn nhé"
    if "nhé" in raw:
        return "nhé"
    return None

def to_logical_and_proc(sem):
    intent = sem.get("intent")
    subj = sem.get("subject") or "user"
    qty = sem.get("quantity") if sem.get("quantity") is not None else 1
    item = sem.get("item") or "?"
    detail = sem.get("detail") or ""
    time = sem.get("time") or ""
    addr = sem.get("address") or ""
    order_ref = sem.get("order_ref") or ""
    add_note = sem.get("add_note") or ""
    if intent == "list_menu":
        lf = "list_menu()"
        proc = "PROC: RETURN_MENU_LIST()"
    elif intent == "ask_price":
        lf = f"price('{item}')"
        proc = f"PROC: QUERY_PRICE(item='{item}')"
    elif intent in ("availability_query","yesno_query"):
        lf = f"exists('{item}')"
        proc = f"PROC: CHECK_EXISTENCE(item='{item}')"
    elif intent == "order_status":
        lf = "order_status(user)"
        proc = "PROC: GET_USER_ORDERS(user)"
    elif intent == "cancel":
        lf = f"cancel(item='{item}', ref='{order_ref}')"
        proc = f"PROC: REMOVE_FROM_ORDER(user, item='{item}', ref='{order_ref}')"
    elif intent == "add":
        lf = f"add(item='{item}', qty={qty}, note='{add_note}')"
        proc = f"PROC: APPEND_TO_ORDER(user, item='{item}', qty={qty}, note='{add_note}')"
    elif intent == "order" or intent == "delivery_time_query":
        if sem.get("want") or ("đặt" in sem.get("raw","") or "muốn" in sem.get("raw","")):
            lf = f"order(item='{item}', qty={qty}, detail='{detail}', time='{time}', address='{addr}')"
            proc = f"PROC: CREATE_ORDER(user, item='{item}', qty={qty}, detail='{detail}', time='{time}', address='{addr}')"
        else:
            lf = f"query_delivery_time(item='{item}', time='{time}')"
            proc = f"PROC: QUERY_DELIVERY_TIME(item='{item}', time='{time}')"
    else:
        lf = f"unknown(raw='{sem.get('raw','')}')"
        proc = "PROC: NO_OP()"
    return lf, proc

def main():
    out_lines = []
    for s in QUERIES:
        raw = s.strip()
        raw_lower = raw.lower()
        tokens = [t for t in re.split(r"\s+", raw_lower) if t]
        sem = {}
        sem['raw'] = raw_lower
        sem['intent'] = detect_intent(tokens, raw_lower)
        sem['subject'] = next((t for t in ["tôi","mình","tớ","tui"] if t in tokens), None)
        sem['want'] = next((w for w in ["muốn","sẽ","định","cần"] if w in tokens), None)
        sem['quantity'] = extract_quantity(tokens)
        sem['item'] = extract_item(tokens)
        sem['detail'] = extract_detail(tokens)
        sem['time'] = extract_time(raw_lower)
        sem['address'] = extract_address(tokens)
        sem['order_ref'] = extract_order_ref(raw_lower)
        sem['add_note'] = extract_add_note(raw_lower)
        lf, proc = to_logical_and_proc(sem)
        out_lines.append(f"=== Query: {raw}")
        out_lines.append("Semantic relations:")
        for k in ['intent','subject','want','quantity','item','detail','time','address','order_ref','add_note']:
            out_lines.append(f"  {k}: {sem.get(k)}")
        out_lines.append("Logical form:")
        out_lines.append(f"  {lf}")
        out_lines.append("Procedural semantics:")
        out_lines.append(f"  {proc}")
        out_lines.append("")

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines))

    print(f"Results have been written to {OUTPUT_PATH}.")

if __name__ == "__main__":
    main()