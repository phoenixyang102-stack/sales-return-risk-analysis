# 銷售訂單退貨率探索與預警分析（SQL + Python + Plotly）

針對電商／多通路銷售訂單資料，結合 **SQLite** 查詢、**促銷檔期比對（`LEFT JOIN` + `COALESCE`）**、**Pandas 分組彙總與規則式預警標記**，以及 **Plotly 互動視覺化**，協助快速定位高退貨風險的「月份 × 產品線 × 通路」組合。

---

## 1. 分析目標與業務情境
退貨不只影響單筆成交，更會侵蝕實際營收與營運處理成本。本專案聚焦三個實務問題：
1. **促銷檔期影響**：促銷期間（開學季、年中慶、週年慶）的退貨表現與非促銷期間相比是否有顯著差異？
2. **時間與產品線走勢**：退貨率是否在特定時間點（如 `2026-07` 之後）出現墊高，集中在哪些產品型號？
3. **風險優先排序**：如何同時考量**樣本數門檻**、**退貨率**與**退貨營收損失**，避免小樣本誤報或忽略高金額衝擊組合？

---

## 2. 專案結構
```text
├── README.md
├── requirements.txt
├── data/
│   ├── sales.db
│   └── return_summary_with_alert.csv
├── src/
│   ├── day5_return_alert.py
│   └── day6_return_charts.py
└── outputs/
    ├── chart1_return_trend.html
    └── chart2_risk_matrix.html