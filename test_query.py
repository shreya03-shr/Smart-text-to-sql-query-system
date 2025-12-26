# test_query.py
from pipeline import answer_question

questions = [
    "List all customers and their total number of orders.",
    "Show total revenue per product category.",
    "Which customer ordered laptops?",
    "List all orders placed after 2024-07-01 with customer names."
]

for q in questions:
    print("🧠 Question:", q)
    res = answer_question(q)
    print("\n📜 SQL:\n", res["sql"])
    print("\n💬 Explanation:\n", res["explanation"])
    print("=" * 80)

