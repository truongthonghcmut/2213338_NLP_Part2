import os
from semantic_extractor import extract_semantic_relations

OUTPUT_PATH = "output/qhvp.txt"
# Custom database menus
FOOD_MENU = {
    "phở bò": {"type": "food", "name": "phở", "meat": "bò", "price": 45000},
    "phở gà": {"type": "food", "name": "phở", "meat": "gà", "price": 40000},
    "cháo gà": {"type": "food", "name": "cháo", "meat": "gà", "price": 30000}
}

DRINK_MENU = {
    "trà sữa": {"type": "drink", "name": "trà sữa", "price": 30000},
    "nước cam": {"type": "drink", "name": "nước cam", "price": 25000},
    "cà phê": {"type": "drink", "name": "cà phê", "price": 25000},
    "sinh tố xoài": {"type": "drink", "name": "sinh tố xoài", "price": 35000}
}

def map_intent_to_action(intent):
    if intent == "order":
        return "INSERT_ORDER"
    if intent == "cancel":
        return "DELETE_ORDER"
    if intent == "add":
        return "APPEND_ORDER"
    if intent == "ask_price":
        return "QUERY_PRICE"
    if intent == "availability_query":
        return "CHECK_AVAILABLE"
    if intent == "delivery_time_query":
        return "ASK_DELIVERY_TIME"
    return "UNKNOWN_ACTION"

def map_item_to_db(item):
    item = item.lower().strip()
    if item in FOOD_MENU:
        data = FOOD_MENU[item]
        return f"food(name='{data['name']}', meat='{data['meat']}')"
    if item in DRINK_MENU:
        data = DRINK_MENU[item]
        return f"drink(name='{data['name']}')"
    return "unknown_item"

def create_qhvp(query, semantic_relations):
    qhvp = []
    intent = next((v for k, v in semantic_relations if k == "intent"), None)
    qhvp.append(("action", map_intent_to_action(intent)))
    qty = next((v for k, v in semantic_relations if k == "quantity"), None)
    if qty:
        qhvp.append(("quantity", qty))
    item = next((v for k, v in semantic_relations if k == "item"), None)
    if item:
        qhvp.append(("db_item", map_item_to_db(item)))
    detail = next((v for k, v in semantic_relations if k == "detail"), None)
    if detail:
        qhvp.append(("detail", detail))
    dtime = next((v for k, v in semantic_relations if k == "delivery_time"), None)
    if dtime:
        qhvp.append(("delivery_time", dtime))
    addr = next((v for k, v in semantic_relations if k == "address"), None)
    if addr:
        qhvp.append(("address", addr))
    oref = next((v for k, v in semantic_relations if k == "order_ref"), None)
    if oref:
        qhvp.append(("order_ref", oref))
    note = next((v for k, v in semantic_relations if k == "add_note"), None)
    if note:
        qhvp.append(("add_note", note))
    return qhvp

QUERIES = [
    "tôi muốn đặt hai nước cam size lớn giao lúc 7 giờ 30 tại công ty",
    "mình muốn hủy trà sữa trong đơn hàng",
    "cà phê còn không",
    "cần hủy sinh tố xoài trong đơn hàng",
    "muốn hủy phở bò trong đơn hàng"
]

def main():
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for q in QUERIES:
            sem = extract_semantic_relations(q.split())
            f.write(f"=== Query: {q}\n")
            f.write("Grammatical relations - database:\n")
            qhvp = create_qhvp(q, sem)
            for k, v in qhvp:
                f.write(f"  {k}: {v}\n")
            f.write("\n")
    print(f"Results have been written to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
