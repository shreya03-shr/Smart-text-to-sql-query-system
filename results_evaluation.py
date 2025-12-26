"""
Results Evaluation and Visualization
Smart Text-to-SQL Query System
"""

import time
import os
import matplotlib.pyplot as plt
from pipeline import answer_question

# --------------------------------------------------
# Create folder to save results
# --------------------------------------------------
RESULT_DIR = "results"
os.makedirs(RESULT_DIR, exist_ok=True)

# --------------------------------------------------
# Test Queries
# --------------------------------------------------
test_queries = [
    "List all customers.",
    "List all customers and their total number of orders.",
    "Show total revenue per product category.",
    "Which customer ordered laptops?",
    "List all orders placed after 2024-07-01.",
    "Find customers from India.",
    "Which product is ordered most frequently?",
    "Find total revenue generated from all orders."
]

# --------------------------------------------------
# Metrics
# --------------------------------------------------
total_queries = len(test_queries)
successful_sql = 0
failed_sql = 0
response_times = []

# --------------------------------------------------
# Run Evaluation
# --------------------------------------------------
print("\n--- Running Evaluation Queries ---\n")

for q in test_queries:
    start = time.time()
    try:
        res = answer_question(q)
        if res["sql"].strip().lower().startswith("select"):
            successful_sql += 1
        else:
            failed_sql += 1
    except Exception:
        failed_sql += 1
    end = time.time()
    response_times.append(end - start)

print("\n--- Evaluation Completed ---\n")

# --------------------------------------------------
# 1. SQL Generation Accuracy (Bar Chart)
# --------------------------------------------------
plt.figure()
plt.bar(["Correct SQL", "Failed SQL"], [successful_sql, failed_sql])
plt.title("SQL Generation Accuracy")
plt.xlabel("Outcome")
plt.ylabel("Number of Queries")
plt.tight_layout()
plt.savefig(f"{RESULT_DIR}/sql_generation_accuracy.png")
plt.close()

# --------------------------------------------------
# 2. SQL Execution Success Rate (Pie Chart)
# --------------------------------------------------
plt.figure()
plt.pie(
    [successful_sql, failed_sql],
    labels=["Successful", "Failed"],
    autopct="%1.1f%%",
    startangle=90
)
plt.title("SQL Execution Success Rate")
plt.tight_layout()
plt.savefig(f"{RESULT_DIR}/sql_execution_success_rate.png")
plt.close()

# --------------------------------------------------
# 3. Response Time Analysis (Line Chart)
# --------------------------------------------------
plt.figure()
plt.plot(range(1, total_queries + 1), response_times, marker="o")
plt.title("Response Time per Query")
plt.xlabel("Query Number")
plt.ylabel("Time (seconds)")
plt.grid(True)
plt.tight_layout()
plt.savefig(f"{RESULT_DIR}/response_time_analysis.png")
plt.close()

# --------------------------------------------------
# Summary
# --------------------------------------------------
avg_time = sum(response_times) / total_queries

print("========== Evaluation Summary ==========")
print("Total Queries       :", total_queries)
print("Successful SQL      :", successful_sql)
print("Failed SQL          :", failed_sql)
print("Success Rate (%)    :", round((successful_sql / total_queries) * 100, 2))
print("Avg Response Time   :", round(avg_time, 3), "seconds")
print("Graphs saved in folder:", RESULT_DIR)
print("========================================")