from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
db_path = BASE_DIR / "data" / "sales.db"
out_csv = BASE_DIR / "data" / "return_summary_with_alert.csv"

conn = sqlite3.connect(db_path)

# 1. 連線 SQLite 並讀取訂單（順便帶出是否落在促銷檔期）
conn = sqlite3.connect("sales.db")

query = """
SELECT
    s.order_id,
    s.order_date,
    SUBSTR(s.order_date, 1, 7) AS year_month,
    s.product_model,
    s.channel,
    s.region,
    s.revenue,
    s.total_cost,
    s.is_returned,
    COALESCE(p.promo_name, '非促銷期間') AS promo_period
FROM sales_orders AS s
LEFT JOIN promotions AS p
    ON s.order_date BETWEEN p.start_date AND p.end_date;
"""

df_orders = pd.read_sql_query(query, conn)
conn.close()

# 2. 依「月份 x 產品線 x 通路」彙總退貨表現
df_summary = (
    df_orders.groupby(["year_month", "product_model", "channel"], as_index=False)
    .agg(
        order_count=("order_id", "count"),
        returned_orders=("is_returned", "sum"),
        total_revenue=("revenue", "sum"),
        returned_revenue=("revenue", lambda x: x[df_orders.loc[x.index, "is_returned"] == 1].sum()),
    )
)
print(df_summary)
df_summary["return_rate_pct"] = (
    df_summary["returned_orders"] / df_summary["order_count"] * 100
).round(2)

# 3. 加上退貨預警規則（可依業務門檻調整）
# 門檻設計原則：同時看「退貨率」與「樣本數」，避免小樣本（例如只有 2 筆退 1 筆變 50%）誤報
def flag_return_alert(row):
    if row["order_count"] < 15:
        return "樣本數偏少觀察"
    elif row["return_rate_pct"] >= 20.0:
        return "🔴 高風險預警 (>=20%)"
    elif row["return_rate_pct"] >= 12.0:
        return "🟡 中度留意 (12%-20%)"
    else:
        return "🟢 正常 (<12%)"

df_summary["alert_level"] = df_summary.apply(flag_return_alert, axis=1)

# 4. 印出高風險與中度留意清單（依退貨率由高到低排序）
df_alerts = df_summary[df_summary["alert_level"].str.contains("高風險|中度留意")].sort_values(
    by=["return_rate_pct", "returned_orders"], ascending=[False, False]
)

print(f"總彙總組數：{len(df_summary)} 組 | 需留意（高風險/中度）：{len(df_alerts)} 組\n")
print("=== 退貨預警清單（前 20 筆）===")
print(
    df_alerts[
        ["year_month", "product_model", "channel", "order_count", "returned_orders", "return_rate_pct", "returned_revenue", "alert_level"]
    ]
    .head(20)
    .to_string(index=False)
)

# 5. 匯出摘要表，方便 Day 6-8 畫圖或整理 GitHub 作品
df_summary.to_csv(out_csv, index=False, encoding="utf-8-sig")
print("\n已輸出摘要檔：return_summary_with_alert.csv")

df_jul = df_summary[
    (df_summary["year_month"] == "2026-07")
    & (df_summary["alert_level"].str.contains("高風險|中度留意"))
].sort_values(by="return_rate_pct", ascending=False)

print("\n=== 2026-07 需留意組合明細 ===")
print(
    df_jul[
        ["product_model", "channel", "order_count", "returned_orders", "return_rate_pct", "returned_revenue", "alert_level"]
    ].to_string(index=False)
)