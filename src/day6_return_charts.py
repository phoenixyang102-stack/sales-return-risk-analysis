from pathlib import Path
import pandas as pd
import plotly.express as px

BASE_DIR = Path(__file__).resolve().parent.parent
csv_path = BASE_DIR / "data" / "return_summary_with_alert.csv"
out_dir = BASE_DIR / "outputs"
out_dir.mkdir(exist_ok=True)

df = pd.read_csv(csv_path, encoding="utf-8-sig")

# ---------------------------------------------------------
# 圖表 1：各產品線「月度加權退貨率」趨勢圖
# ---------------------------------------------------------
# 先依 year_month 與 product_model 加權彙總，避免單一通路小樣本干擾主線
df_trend = (
    df.groupby(["year_month", "product_model"], as_index=False)
    .agg(
        order_count=("order_count", "sum"),
        returned_orders=("returned_orders", "sum"),
        returned_revenue=("returned_revenue", "sum"),
    )
    .sort_values(["year_month", "product_model"])
)
df_trend["weighted_return_rate_pct"] = (
    df_trend["returned_orders"] / df_trend["order_count"] * 100
).round(2)

fig_trend = px.line(
    df_trend,
    x="year_month",
    y="weighted_return_rate_pct",
    color="product_model",
    markers=True,
    title="各產品線月度退貨率趨勢（%）",
    labels={
        "year_month": "月份",
        "weighted_return_rate_pct": "加權退貨率 (%)",
        "product_model": "產品型號",
        "order_count": "訂單數",
        "returned_orders": "退貨數",
        "returned_revenue": "退貨營收損失",
    },
    hover_data=["order_count", "returned_orders", "returned_revenue"],
)

fig_trend.add_hline(
    y=20,
    line_dash="dash",
    line_color="crimson",
    annotation_text="高風險門檻 20%",
    annotation_position="top left",
)
fig_trend.add_hline(
    y=12,
    line_dash="dot",
    line_color="goldenrod",
    annotation_text="中度留意門檻 12%",
    annotation_position="bottom left",
)
fig_trend.update_layout(hovermode="x unified", template="plotly_white")
fig_trend.write_html("chart1_return_trend.html")

# ---------------------------------------------------------
# 圖表 2：高風險／中度留意組合氣泡圖（退貨率 vs. 退貨金額，氣泡大小＝退貨筆數）
# ---------------------------------------------------------
df_focus = df[df["alert_level"].str.contains("高風險|中度留意", na=False)].copy()
df_focus["combo_label"] = (
    df_focus["year_month"].astype(str)
    + " | "
    + df_focus["product_model"].astype(str)
    + " | "
    + df_focus["channel"].astype(str)
)

fig_bubble = px.scatter(
    df_focus,
    x="return_rate_pct",
    y="returned_revenue",
    size="returned_orders",
    color="alert_level",
    hover_name="combo_label",
    hover_data={
        "year_month": True,
        "product_model": True,
        "channel": True,
        "order_count": True,
        "returned_orders": True,
        "return_rate_pct": True,
        "returned_revenue": ":,.0f",
    },
    title="需留意組合風險矩陣：退貨率（%）vs. 退貨營收損失",
    labels={
        "return_rate_pct": "退貨率 (%)",
        "returned_revenue": "退貨營收損失",
        "returned_orders": "退貨筆數",
        "alert_level": "預警等級",
    },
    color_discrete_map={
        "🔴 高風險預警 (>=20%)": "#d62728",
        "🟡 中度留意 (12%-20%)": "#e69f00",
    },
    template="plotly_white",
)
fig_trend.write_html(out_dir / "chart1_return_trend.html")
fig_bubble.write_html(out_dir / "chart2_risk_matrix.html")

print("已完成兩張互動圖表輸出：")
print("1. chart1_return_trend.html（月度退貨率趨勢）")
print("2. chart2_risk_matrix.html（高風險／中度留意組合矩陣）")