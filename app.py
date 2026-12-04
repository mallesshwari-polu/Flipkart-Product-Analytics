import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
import streamlit as st
from streamlit_option_menu import option_menu

# Page configuration
st.set_page_config(page_title='Flipkart Product Analytics', layout='wide')

# --- DATABASE CONNECTION ---
USERNAME = 'root'
PASSWORD = 'your_password'  # <--- Replace with your MySQL root password
HOST = '127.0.0.1'
DATABASE = 'flipkart'


@st.cache_resource
def get_engine():
  return create_engine(
      f'mysql+pymysql://{USERNAME}:{PASSWORD}@{HOST}/{DATABASE}'
  )


engine = get_engine()


def run_query(query):
  with engine.connect() as conn:
    return pd.read_sql(text(query), conn)


# --- SIDEBAR NAVIGATION ---
with st.sidebar:
  st.title('🛒 Flipkart BI App')
  selected = option_menu(
      menu_title='Navigation',
      options=[
          'Dashboard',
          'Data Explorer',
          'CRUD Operations',
          'SQL Query Explorer',
      ],
      icons=['bar-chart-line', 'search', 'pencil-square', 'database'],
      default_index=0,
  )

# ==========================================
# PAGE 1: DASHBOARD
# ==========================================
if selected == 'Dashboard':
  st.title('📊 Flipkart Product Analytics Dashboard')
  df = run_query('SELECT * FROM flipkart_other_products')

  # KPI Cards
  col1, col2, col3, col4 = st.columns(4)
  col1.metric('Total Products', f'{len(df):,}')
  col2.metric('Avg Discount Price', f"₹{df['discount_price'].mean():,.2f}")
  col3.metric('Average Rating', f"{df['rating'].mean():.2f} ⭐")
  col4.metric('Avg Discount %', f"{df['discount_percentage'].mean():.1f}%")

  st.divider()

  # Charts
  c1, c2 = st.columns(2)
  with c1:
    cat_counts = df['category'].value_counts().reset_index()
    cat_counts.columns = ['Category', 'Count']
    fig1 = px.bar(
        cat_counts,
        x='Category',
        y='Count',
        color='Category',
        title='Products by Category',
    )
    st.plotly_chart(fig1, use_container_width=True)

  with c2:
    df_sellers = run_query(
        'SELECT stock_status, COUNT(*) as count FROM seller_performance GROUP'
        ' BY stock_status'
    )
    fig2 = px.pie(
        df_sellers,
        names='stock_status',
        values='count',
        hole=0.4,
        title='Seller Stock Status',
    )
    st.plotly_chart(fig2, use_container_width=True)

# ==========================================
# PAGE 2: DATA EXPLORER
# ==========================================
elif selected == 'Data Explorer':
  st.title('🔍 Product Data Explorer')
  df = run_query('SELECT * FROM flipkart_other_products')

  # Filters
  f1, f2, f3 = st.columns(3)
  cats = f1.multiselect(
      'Select Category',
      options=df['category'].unique(),
      default=df['category'].unique(),
  )
  rating_cats = f2.multiselect(
      'Rating Category',
      options=df['rating_category'].unique(),
      default=df['rating_category'].unique(),
  )
  max_price = int(df['discount_price'].max())
  price_range = f3.slider(
      'Max Discount Price (₹)', min_value=0, max_value=max_price, value=max_price
  )

  filtered_df = df[
      (df['category'].isin(cats))
      & (df['rating_category'].isin(rating_cats))
      & (df['discount_price'] <= price_range)
  ]

  st.write(f'Showing **{len(filtered_df):,}** matching products')
  st.dataframe(filtered_df.head(500), use_container_width=True)

  # Download Button
  csv_data = filtered_df.to_csv(index=False).encode('utf-8')
  st.download_button(
      '⬇️ Download Filtered CSV',
      data=csv_data,
      file_name='filtered_flipkart_products.csv',
      mime='text/csv',
  )

# ==========================================
# PAGE 3: CRUD OPERATIONS
# ==========================================
elif selected == 'CRUD Operations':
  st.title('🛠️ Manage Products (MySQL CRUD)')
  operation = st.radio(
      'Choose Operation',
      [
          'Create (Add Product)',
          'Read (Search Product)',
          'Update Price',
          'Delete Product',
      ],
      horizontal=True,
  )

  if operation == 'Create (Add Product)':
    with st.form('add_form'):
      pid = st.text_input('Product ID (e.g., 999999)')
      pname = st.text_input('Product Name')
      cat = st.selectbox('Category', ['Electronics', 'Fashion', 'Sports'])
      subcat = st.text_input('Sub-Category', value='General')
      brand = st.text_input('Brand')
      r_price = st.number_input('Retail Price', min_value=1.0, value=1000.0)
      d_price = st.number_input('Discount Price', min_value=1.0, value=800.0)
      rating = st.slider('Rating', 0.0, 5.0, 4.5, 0.1)
      submitted = st.form_submit_button('Add Product')

      if submitted and pid and pname:
        disc_amt = r_price - d_price
        disc_pct = round((disc_amt / r_price) * 100, 2)
        r_cat = (
            'Excellent'
            if rating >= 4.0
            else ('Good' if rating >= 3.0 else 'Average')
        )
        query = text("""
                    INSERT INTO flipkart_other_products 
                    (product_id, product_name, category, sub_category, brand, retail_price, discount_price, discount_amount, price_difference, discount_percentage, rating, rating_category, num_reviews)
                    VALUES (:pid, :pname, :cat, :subcat, :brand, :rp, :dp, :da, :pd, :dpct, :rat, :rcat, 0)
                """)
        with engine.begin() as conn:
          conn.execute(
              query,
              {
                  'pid': pid,
                  'pname': pname,
                  'cat': cat,
                  'subcat': subcat,
                  'brand': brand,
                  'rp': r_price,
                  'dp': d_price,
                  'da': disc_amt,
                  'pd': disc_amt,
                  'dpct': disc_pct,
                  'rat': rating,
                  'rcat': r_cat,
              },
          )
        st.success(f'Product {pid} added to MySQL!')

  elif operation == 'Read (Search Product)':
    search_id = st.text_input('Enter Product ID to search:')
    if search_id:
      res = run_query(
          f"SELECT * FROM flipkart_other_products WHERE product_id = '{search_id}'"
      )
      st.dataframe(res)

  elif operation == 'Update Price':
    with st.form('update_form'):
      upd_id = st.text_input('Product ID to Update')
      new_d_price = st.number_input('New Discount Price', min_value=1.0)
      if st.form_submit_button('Update Product'):
        with engine.begin() as conn:
          conn.execute(
              text(
                  'UPDATE flipkart_other_products SET discount_price = :dp'
                  ' WHERE product_id = :pid'
              ),
              {'dp': new_d_price, 'pid': upd_id},
          )
        st.success(f'Updated price for Product ID {upd_id}!')

  elif operation == 'Delete Product':
    del_id = st.text_input('Product ID to Delete')
    if st.button('Delete Product', type='primary') and del_id:
      with engine.begin() as conn:
        conn.execute(
            text('DELETE FROM flipkart_other_products WHERE product_id = :pid'),
            {'pid': del_id},
        )
      st.warning(f'Deleted Product ID {del_id} from MySQL!')

# ==========================================
# PAGE 4: SQL QUERY EXPLORER
# ==========================================
elif selected == 'SQL Query Explorer':
  st.title('💻 Live SQL Query Explorer')

  queries = {
      'Q1: Total Products & Avg Price by Category': (
          'SELECT category, COUNT(*) AS total_products,'
          ' ROUND(AVG(discount_price), 2) AS avg_discount_price FROM'
          ' flipkart_other_products GROUP BY category ORDER BY total_products'
          ' DESC;'
      ),
      'Q2: Top 10 Highest-Rated Brands (50+ items)': (
          'SELECT brand, COUNT(*) AS product_count, ROUND(AVG(rating), 2) AS'
          ' avg_rating FROM flipkart_other_products GROUP BY brand HAVING'
          ' COUNT(*) >= 50 ORDER BY avg_rating DESC LIMIT 10;'
      ),
      'Q3: Subcategories with >100 Listings': (
          'SELECT category, sub_category, COUNT(*) AS listing_count FROM'
          ' flipkart_other_products GROUP BY category, sub_category HAVING'
          ' COUNT(*) > 100 ORDER BY listing_count DESC;'
      ),
      'Q4: Rating Category Breakdown': (
          'SELECT rating_category, COUNT(*) AS total_items,'
          ' ROUND(AVG(discount_percentage), 2) AS avg_discount_pct FROM'
          ' flipkart_other_products GROUP BY rating_category;'
      ),
      'Q5: Products Above Average Discount Price (Subquery)': (
          'SELECT product_id, product_name, category, discount_price FROM'
          ' flipkart_other_products WHERE discount_price > (SELECT'
          ' AVG(discount_price) FROM flipkart_other_products) ORDER BY'
          ' discount_price DESC LIMIT 20;'
      ),
      'Q6: Top Sellers by Listings & Rating': (
          'SELECT seller_name, COUNT(*) AS total_listings, ROUND(AVG(rating),'
          ' 2) AS avg_seller_rating FROM seller_performance GROUP BY'
          ' seller_name ORDER BY total_listings DESC LIMIT 10;'
      ),
      'Q7: Seller Stock Status Breakdown': (
          'SELECT stock_status, COUNT(*) AS product_count, ROUND(COUNT(*) *'
          ' 100.0 / (SELECT COUNT(*) FROM seller_performance), 2) AS percentage'
          ' FROM seller_performance GROUP BY stock_status;'
      ),
      'Q8: Top 10 Most Reviewed Products (Catalog)': (
          'SELECT product_id, product_name, brand, rating, review_count,'
          ' discount_price FROM category_catalog ORDER BY review_count DESC'
          ' LIMIT 10;'
      ),
        "Q9: Seller Stock Breakdown vs Overall Seller Metrics (JOIN)": (
            "SELECT s.seller_name, s.stock_status, COUNT(s.product_id) AS items_in_status, "
            "ROUND(AVG(s.rating), 2) AS avg_status_rating, summary.total_seller_products, "
            "summary.overall_seller_rating FROM seller_performance s "
            "JOIN (SELECT seller_name, COUNT(*) AS total_seller_products, ROUND(AVG(rating), 2) AS overall_seller_rating "
            "FROM seller_performance GROUP BY seller_name) summary ON s.seller_name = summary.seller_name "
            "GROUP BY s.seller_name, s.stock_status, summary.total_seller_products, summary.overall_seller_rating "
            "ORDER BY summary.total_seller_products DESC;"
        ),
        "Q10: High Discount Products >70% Across Tables (UNION ALL)": (
            "SELECT 'Other Products' AS source_table, product_id, product_name, brand, discount_percentage "
            "FROM flipkart_other_products WHERE discount_percentage > 70 "
            "UNION ALL "
            "SELECT 'Category Catalog' AS source_table, product_id, product_name, brand, discount_percentage "
            "FROM category_catalog WHERE discount_percentage > 70 LIMIT 25;"
        )
    }
  selected_q = st.selectbox("Choose a Business Query:", list(queries.keys()))
  st.code(queries[selected_q], language="sql")

if st.button("Run Query ▶️"):
    result_df = run_query(queries[selected_q])
    st.dataframe(result_df, use_container_width=True)

