USE flipkart;

-- Q1: Total products and average discount price per category
SELECT category, COUNT(*) AS total_products, ROUND(AVG(discount_price), 2) AS avg_discount_price
FROM flipkart_other_products
GROUP BY category
ORDER BY total_products DESC;

-- Q2: Top 10 highest-rated brands (with at least 50 products)
SELECT brand, COUNT(*) AS product_count, ROUND(AVG(rating), 2) AS avg_rating
FROM flipkart_other_products
GROUP BY brand
HAVING COUNT(*) >= 50
ORDER BY avg_rating DESC
LIMIT 10;

-- Q3: Categories with more than 100 listings (HAVING clause)
SELECT category, sub_category, COUNT(*) AS listing_count
FROM flipkart_other_products
GROUP BY category, sub_category
HAVING COUNT(*) > 100
ORDER BY listing_count DESC;

-- Q4: Product distribution across rating categories (Excellent, Good, Average)
SELECT rating_category, COUNT(*) AS total_items, ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM flipkart_other_products
GROUP BY rating_category;

-- Q5: Subquery - Products priced higher than the overall average discount price
SELECT product_id, product_name, category, discount_price
FROM flipkart_other_products
WHERE discount_price > (SELECT AVG(discount_price) FROM flipkart_other_products)
ORDER BY discount_price DESC
LIMIT 20;

-- Q6: Top 10 sellers by total product listings and average rating
SELECT seller_name, COUNT(*) AS total_listings, ROUND(AVG(rating), 2) AS avg_seller_rating
FROM seller_performance
GROUP BY seller_name
ORDER BY total_listings DESC
LIMIT 10;

-- DESCRIBE seller_performance;


-- Q7: Stock status breakdown across sellers
SELECT stock_status, COUNT(*) AS product_count, ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM seller_performance), 2) AS percentage
FROM seller_performance
GROUP BY stock_status;

-- Q8: Top 10 most reviewed products from Category Catalog
SELECT product_id, product_name, brand, rating, review_count, discount_price
FROM category_catalog
ORDER BY review_count DESC
LIMIT 10;

-- Q9: JOIN - Combine individual product listings with their seller's overall summary metrics
SELECT 
    s.seller_name,
    s.stock_status,
    COUNT(s.product_id) AS items_in_status,
    ROUND(AVG(s.rating), 2) AS avg_status_rating,
    summary.total_seller_products,
    summary.overall_seller_rating
FROM seller_performance s
JOIN (
    SELECT 
        seller_name, 
        COUNT(*) AS total_seller_products, 
        ROUND(AVG(rating), 2) AS overall_seller_rating
    FROM seller_performance
    GROUP BY seller_name
) summary ON s.seller_name = summary.seller_name
GROUP BY s.seller_name, s.stock_status, summary.total_seller_products, summary.overall_seller_rating
ORDER BY summary.total_seller_products DESC, s.stock_status;

-- Q10: UNION ALL - Combined high-discount products (>70% off) across Other Products and Category Catalog
SELECT 'Other Products' AS source_table, product_id, product_name, brand, discount_percentage
FROM flipkart_other_products
WHERE discount_percentage > 70
UNION ALL
SELECT 'Category Catalog' AS source_table, product_id, product_name, brand, discount_percentage
FROM category_catalog
WHERE discount_percentage > 70
LIMIT 25;
