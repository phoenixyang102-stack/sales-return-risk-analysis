import sqlite3
import pandas as pd

conn = sqlite3.connect("sales.db")
sql_day4 = """
SELECT
    COALESCE(p.promo_name, '非促銷期間') AS promo_period,
    COUNT(s.order_id) AS order_count,
    SUM(s.revenue) AS total_revenue,
    ROUND(CAST(SUM(s.is_returned) AS FLOAT) / COUNT(s.order_id) * 100, 2) AS return_rate_pct
FROM sales_orders AS s
LEFT JOIN promotions AS p
    ON s.order_date BETWEEN p.start_date AND p.end_date
GROUP BY COALESCE(p.promo_name, '非促銷期間')
ORDER BY order_count DESC;
"""

df_day4 = pd.read_sql_query(sql_day4, conn)
print("=== Day 4：促銷檔期 vs. 非促銷期間表現 ===")
print(df_day4.to_string(index=False))

# ---------------------------------------------------------
# 查詢 ：非促銷期間和其他時間的比較
# ---------------------------------------------------------
sql_combined_return = """
SELECT
    CASE WHEN p.promo_id IS NOT NULL THEN '促銷期' ELSE '非促銷期' END AS period_group,
    COUNT(s.order_id) AS total_orders,
    SUM(s.is_returned) AS returned_orders,
    ROUND(CAST(SUM(s.is_returned) AS FLOAT) / COUNT(s.order_id) * 100, 2) AS return_rate_pct
FROM sales_orders AS s
LEFT JOIN promotions AS p
    ON s.order_date BETWEEN p.start_date AND p.end_date
GROUP BY CASE WHEN p.promo_id IS NOT NULL THEN '促銷期' ELSE '非促銷期' END
ORDER BY period_group;
"""

df_return_cmp = pd.read_sql_query(sql_combined_return, conn)
print("=== 合併促銷期 vs. 非促銷期：退貨率比較 ===")
print(df_return_cmp.to_string(index=False))

conn.close()