from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "sales.db"
conn = sqlite3.connect(DB_PATH)

# ---------------------------------------------------------
# 查詢 1：各產品線的「總營收、總毛利、毛利率」表現
# ---------------------------------------------------------
sql_1 = """
SELECT
    product_model,
    COUNT(*) AS order_count,
    SUM(revenue) AS total_revenue,
    SUM(revenue - total_cost) AS gross_profit,
    ROUND(CAST(SUM(revenue - total_cost) AS FLOAT) / SUM(revenue) * 100, 2) AS gross_margin_pct
FROM sales_orders
GROUP BY product_model
ORDER BY gross_profit DESC;
"""
print("=== 1. 各產品線營收與毛利率 ===")
print(pd.read_sql_query(sql_1, conn).to_string(index=False))
print()

# ---------------------------------------------------------
# 查詢 2：各通路 × 各產品線的「退貨率排行」（找出異常高退貨組合）
# ---------------------------------------------------------
sql_2 = """
SELECT
    channel,
    product_model,
    COUNT(*) AS total_orders,
    SUM(is_returned) AS returned_orders,
    ROUND(CAST(SUM(is_returned) AS FLOAT) / COUNT(*) * 100, 2) AS return_rate_pct
FROM sales_orders
GROUP BY channel, product_model
HAVING COUNT(*) >= 50
ORDER BY return_rate_pct DESC
LIMIT 10;
"""
print("=== 2. 退貨率前 10 高的（通路 x 產品線）組合 ===")
print(pd.read_sql_query(sql_2, conn).to_string(index=False))
print()

# ---------------------------------------------------------
# 查詢 3：每月營收與退貨率趨勢（用 SUBSTR 抓出 YYYY-MM）
# ---------------------------------------------------------
sql_3 = """
SELECT
    SUBSTR(order_date, 1, 7) AS year_month,
    SUM(revenue) AS monthly_revenue,
    ROUND(CAST(SUM(is_returned) AS FLOAT) / COUNT(*) * 100, 2) AS monthly_return_rate_pct
FROM sales_orders
GROUP BY SUBSTR(order_date, 1, 7)
ORDER BY year_month;
"""
print("=== 3. 每月營收與退貨率趨勢 ===")
print(pd.read_sql_query(sql_3, conn).to_string(index=False))

sql_check_1 = """
SELECT
    SUBSTR(order_date, 1, 7) AS year_month,
    COUNT(*) AS orders,
    SUM(is_returned) AS returned_orders,
    ROUND(CAST(SUM(is_returned) AS FLOAT) / COUNT(*) * 100, 2) AS return_rate_pct
FROM sales_orders
WHERE product_model = 'NB-Gaming'
  AND channel = '電商平台'
GROUP BY SUBSTR(order_date, 1, 7)
ORDER BY year_month;
"""
print("=== 驗證 1：NB-Gaming 在電商平台的各月退貨率 ===")
print(pd.read_sql_query(sql_check_1, conn).to_string(index=False))
print()

sql_check_2 = """
SELECT
    product_model,
    COUNT(*) AS orders,
    SUM(is_returned) AS returned_orders,
    ROUND(CAST(SUM(is_returned) AS FLOAT) / COUNT(*) * 100, 2) AS return_rate_pct
FROM sales_orders
WHERE SUBSTR(order_date, 1, 7) = '2026-07'
GROUP BY product_model 
HAVING SUM(is_returned) > 0
ORDER BY returned_orders DESC, return_rate_pct DESC;
"""
print("=== 驗證 2：2026-07 各產品 x 通路退貨分佈 ===")
print(pd.read_sql_query(sql_check_2, conn).to_string(index=False))
print()
conn.close()