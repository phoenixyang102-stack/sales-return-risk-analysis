from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "sales.db"
SAMPLE_CSV_PATH = DATA_DIR / "sales_sample_top20.csv"

# 設定隨機種子，確保每次產生的資料一致、可重現
rng = np.random.default_rng(42)

n_rows = 5000

# 1. 產品線與對應售價、成本區間
products = {
    "NB-Pro": {"price": (32000, 48000), "cost_ratio": (0.72, 0.80)},
    "NB-Air": {"price": (24000, 36000), "cost_ratio": (0.70, 0.78)},
    "NB-Gaming": {"price": (38000, 62000), "cost_ratio": (0.74, 0.83)},
    "Monitor-27": {"price": (6500, 12000), "cost_ratio": (0.65, 0.75)},
    "Dock-Hub": {"price": (1800, 3500), "cost_ratio": (0.55, 0.68)},
}
product_names = list(products.keys())

# 2. 通路、地區與日期（近 12 個月）
channels = ["線上商城", "電商平台", "經銷通路", "企業採購"]
regions = ["北區", "中區", "南區", "海外"]
dates = pd.date_range("2025-11-01", "2026-10-31", periods=n_rows)
# 稍微打亂日期分佈，讓每天訂單量有自然起伏
order_dates = pd.to_datetime(rng.choice(dates, size=n_rows, replace=True))

selected_products = rng.choice(
    product_names, size=n_rows, p=[0.28, 0.27, 0.18, 0.15, 0.12]
)
selected_channels = rng.choice(
    channels, size=n_rows, p=[0.25, 0.35, 0.25, 0.15]
)
selected_regions = rng.choice(regions, size=n_rows, p=[0.42, 0.22, 0.20, 0.16])
quantities = rng.choice([1, 2, 3, 5, 10], size=n_rows, p=[0.65, 0.18, 0.09, 0.05, 0.03])

unit_prices = []
unit_costs = []
for prod in selected_products:
    low_p, high_p = products[prod]["price"]
    low_c, high_c = products[prod]["cost_ratio"]
    price = round(float(rng.uniform(low_p, high_p)), -2)
    cost = round(price * float(rng.uniform(low_c, high_c)), 0)
    unit_prices.append(price)
    unit_costs.append(cost)

df_sales = pd.DataFrame({
    "order_id": [f"ORD{100001 + i}" for i in range(n_rows)],
    "order_date": order_dates.strftime("%Y-%m-%d"),
    "product_model": selected_products,
    "channel": selected_channels,
    "region": selected_regions,
    "qty": quantities,
    "unit_price": unit_prices,
    "unit_cost": unit_costs,
})

df_sales["revenue"] = df_sales["qty"] * df_sales["unit_price"]
df_sales["total_cost"] = df_sales["qty"] * df_sales["unit_cost"]

# 3. 模擬退貨情況（刻意在「NB-Gaming + 電商平台」與後期月份埋入較高退貨率，方便後續做異常分析）
base_return_prob = np.full(n_rows, 0.04)
is_gaming_ec = (df_sales["product_model"] == "NB-Gaming") & (df_sales["channel"] == "電商平台")
is_late_period = df_sales["order_date"] >= "2026-07-01"

return_prob = np.where(is_gaming_ec, base_return_prob + 0.08, base_return_prob)
return_prob = np.where(is_late_period, return_prob + 0.03, return_prob)

is_returned = rng.random(n_rows) < return_prob
return_reasons = ["效能/散熱不如預期", "外觀/螢幕瑕疵", "規格不符需求", "到貨延遲/取消"]

df_sales["is_returned"] = is_returned.astype(int)
df_sales["return_reason"] = np.where(
    df_sales["is_returned"] == 1,
    rng.choice(return_reasons, size=n_rows, p=[0.35, 0.25, 0.25, 0.15]),
    None,
)

# 4. 建立促銷檔期表（promotions）
promotions_data = [
    ("PROMO-01", "開學季促銷", "2026-02-15", "2026-03-15", 0.08),
    ("PROMO-02", "年中慶檔期", "2026-06-01", "2026-06-30", 0.10),
    ("PROMO-03", "週年慶特惠", "2026-10-01", "2026-10-31", 0.12),
]
df_promo = pd.DataFrame(
    promotions_data,
    columns=["promo_id", "promo_name", "start_date", "end_date", "discount_rate"],
)

# 5. 寫入 SQLite 資料庫 (data/sales.db) 與匯出 CSV 檢視檔 (data/sales_sample_top20.csv)
conn = sqlite3.connect(DB_PATH)
df_sales.to_sql("sales_orders", conn, if_exists="replace", index=False)
df_promo.to_sql("promotions", conn, if_exists="replace", index=False)
conn.close()

df_sales.head(20).to_csv(SAMPLE_CSV_PATH, index=False, encoding="utf-8-sig")

print(f"完成！已建立 {DB_PATH}（包含 sales_orders 與 promotions 兩張表）及 {SAMPLE_CSV_PATH}")
print("總筆數：", len(df_sales), "｜退貨筆數：", df_sales["is_returned"].sum())