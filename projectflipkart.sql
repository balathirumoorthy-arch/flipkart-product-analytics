CREATE TABLE projectflipkart.`category_catalog` (
    `product_id` INT PRIMARY KEY,
    `product_name` VARCHAR(255),
    `brand` VARCHAR(100),
    `retail_price` FLOAT,
    `discount_price` FLOAT,
    `discount_percentage` FLOAT,
    `discount_amount` FLOAT,
    `rating` FLOAT,
    `review_count` INT,
    `product_url` TEXT
);
USE projectflipkart;
CREATE TABLE flipkart_other_products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(45),
    category VARCHAR(45),
    sub_category VARCHAR(45),
    brand VARCHAR(45),
    retail_price FLOAT,
    discount_price FLOAT,
    discount_percentage FLOAT,
    discount_amount FLOAT,
    price_difference FLOAT,
    rating FLOAT,
    num_reviews INT,
    seller_name VARCHAR(45),
    stock_status VARCHAR(45),
    rating_category VARCHAR(45)
);
USE projectflipkart;

CREATE TABLE seller_performance (
    product_id INT,
    product_name VARCHAR(45),
    rating FLOAT,
    review_count INT,
    stock_status VARCHAR(45),
    rating_category VARCHAR(45),
    seller_name VARCHAR(45)
);

SELECT * FROM flipkart_other_products

-- total number of product listings and the average customer rating

Select COUNT(*) ,
    ROUND(AVG(rating), 2) AS avg_customer_rating
FROM flipkart_other_products

-- minimum, maximum, and average retail price:
SELECT 
    MIN(retail_price) AS min_retail_price,
    MAX(retail_price) AS max_retail_price,
    ROUND(AVG(retail_price), 2) AS avg_retail_price
FROM flipkart_other_products
--  minimum, maximum, and average calculated discount percentage:
SELECT 
    MIN(discount_percentage) AS min_discount_pct,
    MAX(discount_percentage) AS max_discount_pct,
    ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM flipkart_other_products

-- products with a calculated discount percentage greater than 30%:
SELECT 
    product_name,
    retail_price,
    discount_price,
    discount_percentage
FROM flipkart_other_products
WHERE discount_percentage > 30
ORDER BY discount_percentage DESC;

 -- products with a customer rating of 4.0 or higher.
SELECT 
    product_name,
    brand,
    rating,
    review_count
FROM flipkart_other_products
WHERE rating >= 4.0
ORDER BY rating DESC, review_count DESC;

-- number of product listings in each category and subcategory.
SELECT 
    category,
    sub_category,
    COUNT(*) AS listing_count
FROM flipkart_other_products
GROUP BY category, sub_category
ORDER BY category, listing_count DESC;

-- the average calculated discount percentage for each category.
SELECT 
    category,
    ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM flipkart_other_products
GROUP BY category
ORDER BY avg_discount_pct DESC;
-- the average calculated discount percentage for each category.
SELECT 
    category,
    COUNT(*) AS listing_count
FROM flipkart_other_products
GROUP BY category
HAVING COUNT(*) > 100
ORDER BY listing_count DESC;

 -- brands having more than 10 product listings.

SELECT 
    brand,
    COUNT(*) AS listing_count
FROM flipkart_other_products
GROUP BY brand
HAVING COUNT(*) > 10
ORDER BY listing_count DESC;

-- top 10 products with the highest calculated discount percentage
SELECT 
    product_name,
    brand,
    retail_price,
    discount_price,
    discount_percentage
FROM flipkart_other_products
ORDER BY discount_percentage DESC
LIMIT 10;

-- Find sellers whose listed products have more than 10,000 customer reviews in total.

SELECT 
    seller_name,
	SUM(num_reviews) AS total_review_count,
    ROUND(AVG(rating), 2) AS avg_product_rating
FROM flipkart_other_products
GROUP BY seller_name
HAVING SUM(num_reviews > 10000)
ORDER BY total_review_count DESC;

-- Find products whose discount price is higher than the average discount price using a subquer
SELECT 
    product_name,
    category,
    discount_price
FROM flipkart_other_products
WHERE discount_price > (
    SELECT AVG(discount_price) 
    FROM flipkart_other_products
)
ORDER BY discount_price DESC;

-- Combine records from multiple product tables using UNION ALL,
SELECT 
    product_id,
    product_name,
    brand,
    retail_price,
    discount_price,
    rating,
    num_reviews AS review_count,
    seller_name,
    stock_status
FROM flipkart_other_products

UNION ALL

SELECT 
    product_id,
    product_name,
    brand,
    retail_price,
    discount_price,
    rating,
	num_reviews,
    NULL AS seller_name,
    NULL AS stock_status
FROM category_catalog

category_catalog UNION ALL

SELECT 
    product_id,
    product_name,
    NULL AS brand,
    NULL AS retail_price,
    NULL AS discount_price,
    rating,
    num_reviews,
    seller_name,
    stock_status
FROM  seller_performance ;
