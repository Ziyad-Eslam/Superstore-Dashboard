# 📊 Executive Sales & Profitability BI Dashboard

An interactive Business Intelligence web application built with **Streamlit** and **Plotly** to analyze retail sales, profitability, discount impacts, and regional performance using the **Superstore Dataset**.

🔗 https://superstore-dashboard-m9fj8po5chfbwo8apthah4.streamlit.app/ [Add your Streamlit Community Cloud URL here]

---

## ✨ Key Features
- **Dynamic Sidebar Filters:** Filter across Order Date Range, Region, Product Category, and Customer Segment with built-in empty-state handling.
- **Executive KPI Cards:** Real-time calculation of Total Revenue, Net Profit, Profit Margin vs. Store Benchmark, and Average Order Value (AOV).
- **Automated Insight Callout:** Dynamically highlights top-performing regions and most/least profitable sub-categories based on active filters.
- **Interactive Plotly Visualizations:**
  1. **Trend:** Monthly Revenue & Profit trajectory over time.
  2. **Comparison:** Horizontal breakdown of Sales & Profit across Sub-Categories.
  3. **Relationship / Drilldown:** Discount rate vs. Profit scatter analysis with break-even threshold.
- **Filtered Data Export:** One-click CSV download of the active filtered dataset.

---

## 📁 Project Structure
```text
executive-bi-dashboard/
├── .streamlit/
│   └── config.toml          # Custom dark executive theme
├── data/
│   └── superstore.csv       # Cleaned retail dataset
├── .gitignore               # Ignored environment & cache files
├── app.py                   # Main Streamlit BI application
├── README.md                # Project documentation
└── requirements.txt         # Python dependencies
