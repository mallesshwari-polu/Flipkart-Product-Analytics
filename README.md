# 🛒 Flipkart Product Analytics & BI Dashboard

An end-to-end Data Analytics and Business Intelligence project analyzing 100,000+ Flipkart product, category, and seller records using **Python**, **MySQL**, **Power BI**, and **Streamlit**.

## 📁 Project Structure
* `1_data_cleaning_eda.ipynb` — Data ingestion (CSV & nested JSON flattening), cleaning, median imputation, feature engineering, and Seaborn/Matplotlib EDA visualizations.
* `02_business_analysis.sql` — 10 business analysis SQL queries covering aggregations, `HAVING`, subqueries, `JOIN`, and `UNION ALL`.
* `app.py` — Multi-page interactive Streamlit web application (*Dashboard*, *Data Explorer*, *CRUD Operations*, and *Live SQL Query Explorer*) connected to MySQL.
* `Flikart_Analytics_Bi dashboard.pbix` — Interactive Power BI executive dashboard with KPI cards, category/stock charts, and dynamic slicers.
* `*_cleaned.csv` — Cleaned, analysis-ready datasets exported from Phase 2.
* `requirements.txt` — Python dependencies required to run the notebook and Streamlit application.

## 🔍 Key Business Insights
1. **Category Dominance:** Electronics accounts for ~60% of the catalog (~20,000 products), while Fashion and Sports represent ~20% each.
2. **Discount Strategy:** Average discount across products is **48.6%**, with heavy discounts offered equally across both *Excellent* (4.0+) and *Good* (3.0–3.99) rated items.
3. **Inventory & Stock Availability:** **69.85%** of seller listings are *In Stock*, while **19.9%** are in *Limited Stock* and **10.26%** are *Out of Stock*—highlighting key restocking opportunities.
4. **Customer Ratings:** Overall product ratings average **3.99 / 5.0**, with strong customer satisfaction across top-listed brands and sellers.

## 🚀 How to Run the Project
1. **Install Dependencies:** `pip install -r requirements.txt`
2. **Database Setup:** Create a MySQL database named `flipkart`, load the `*_cleaned.csv` tables via `1_data_cleaning_eda.ipynb`, and run queries from `02_business_analysis.sql`.
3. **Launch Streamlit Web App:** Update your MySQL password in `app.py` and run `python -m streamlit run app.py`.
4. **Open Power BI Report:** Open `Flikart_Analytics_Bi dashboard.pbix` in Power BI Desktop.

## 📸 Dashboard Previews

### Power BI Executive Dashboard
<img width="955" height="532" alt="image" src="https://github.com/user-attachments/assets/ad8d4f20-fde6-44d9-81f0-d8f14048ed14" />

### Streamlit web Dashboard
<img width="1915" height="962" alt="image" src="https://github.com/user-attachments/assets/90d00b57-fe55-49b7-914e-188b5dba6e80" />

