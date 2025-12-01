import nltk
from nltk import load_parser
import os

GRAMMAR_PATH = "data/grammar.fcfg"
OUTPUT_PATH = "output/qhnn.txt"

def load_parser_from_cfg():
    return load_parser(GRAMMAR_PATH, trace=0)

def detect_intent(tokens):
    if "hủy" in tokens:
        return "cancel"
    if "thêm" in tokens:
        return "add"
    if "giá" in tokens:
        return "ask_price"
    if "có" in tokens and "không" in tokens:
        return "yesno_query"
    if "còn" in tokens and "không" in tokens:
        return "availability_query"
    if "giao" in tokens:
        return "delivery_time_query"
    if "đặt" in tokens:
        return "order"
    return "unknown"

def extract_subject(tokens):
    SUBJECT_LIST = ["tôi", "mình", "tớ", "tui"]
    for t in tokens:
        if t in SUBJECT_LIST:
            return t
    return None

def extract_want(tokens):
    WANT_LIST = ["muốn", "sẽ", "định", "cần"]
    for t in tokens:
        if t in WANT_LIST:
            return t
    return None

def extract_quantity(tokens):
    NUM_LIST = ["1","2","3","4","5","6","7","8","9","10",
                "một","hai","ba","bốn","năm","sáu","bảy","tám","chín","mười"]
    for t in tokens:
        if t in NUM_LIST:
            return t
    return None

def extract_item(tokens):
    FOOD_LIST = ["phở", "bún", "cơm", "cháo", "mì"]
    DRINK_LIST = ["trà", "sữa", "cà", "phê", "nước", "cam", "sinh", "tố", "pepsi", "sprite"]

    for i in range(len(tokens) - 1):
        if tokens[i] in FOOD_LIST:
            return " ".join(tokens[i:i+2]) if tokens[i+1] else tokens[i]
        if tokens[i] in DRINK_LIST:
            return " ".join(tokens[i:i+2])
    return None

def extract_detail(tokens):
    DETAIL_FRAGMENTS = [
        "ít cay", "vừa cay", "rất cay",
        "size lớn", "size nhỏ",
        "ly to", "ly vừa",
        "ít đường", "nhiều đá", "ít đá", "không đường"
    ]
    joined = " ".join(tokens)
    for d in DETAIL_FRAGMENTS:
        if d in joined:
            return d
    return None

def extract_delivery_time(tokens):
    if "giao" not in tokens:
        return None
    
    try:
        idx = tokens.index("giao")
        return " ".join(tokens[idx:idx+5])
    except:
        return None

def extract_address(tokens):
    ADDRESS_WORDS = ["nhà", "công", "ty", "trường", "văn", "phòng"]
    if "tại" in tokens:
        idx = tokens.index("tại")
        return " ".join(tokens[idx:idx+3])
    return None

def extract_order_ref(tokens):
    if "đơn" in tokens:
        idx = tokens.index("đơn")
        if idx >= 1:
            return " ".join(tokens[idx-1:idx+1])
    return None

def extract_add_note(tokens):
    joined = " ".join(tokens)
    if "vào đơn nhé" in joined:
        return "vào đơn nhé"
    if "nhé" in tokens:
        return "nhé"
    return None

def extract_semantic_relations(tokens):
    relations = []
    relations.append(("intent", detect_intent(tokens)))
    relations.append(("subject", extract_subject(tokens)))
    relations.append(("want", extract_want(tokens)))
    relations.append(("quantity", extract_quantity(tokens)))
    relations.append(("item", extract_item(tokens)))
    relations.append(("detail", extract_detail(tokens)))
    relations.append(("delivery_time", extract_delivery_time(tokens)))
    relations.append(("address", extract_address(tokens)))
    relations.append(("order_ref", extract_order_ref(tokens)))
    relations.append(("add_note", extract_add_note(tokens)))
    return [(k, v) for k, v in relations]

def parse_and_extract(query, parser):
    tokens = query.split()
    try:
        trees = list(parser.parse(tokens))
    except:
        return None, None
    if not trees:
        return None, None
    tree = trees[0]
    semantic = extract_semantic_relations(tokens)
    return tree, semantic

QUERIES = [
    "tôi muốn đặt hai nước cam size lớn giao lúc 7 giờ 30 tại công ty",
    "mình muốn hủy trà sữa trong đơn hàng",
    "cà phê còn không",
    "cần hủy sinh tố xoài trong đơn hàng",
    "muốn hủy phở bò trong đơn hàng"
]

def main():
    parser = load_parser_from_cfg()
    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for q in QUERIES:
            f.write(f"=== Query: {q}\n")
            tree, sem = parse_and_extract(q, parser)
            if tree is None:
                f.write("Cannot parse the sentence.\n\n")
                continue
            f.write("Parse tree:\n")
            f.write(str(tree))
            f.write("\n\nSemantic relations:\n")
            for k, v in sem:
                f.write(f"  {k} = {v}\n")
            f.write("\n")
    print(f"Results have been written to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
