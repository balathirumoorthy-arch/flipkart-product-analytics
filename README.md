Flipkart Product Analytics & Business Intelligence Dashboard
E-commerce platforms continuously process high-volume product, pricing, customer rating, and seller data. Raw data stored in scattered JSON files, CSV formats, or database tables poses challenges for business teams evaluating product performance, customer satisfaction, pricing strategies, and marketplace trends.

This project implements an end-to-end data engineering and analytics pipeline leveraging the Flipkart Product Dataset. It processes raw datasets using Python and Pandas, stores cleaned data in relational MySQL database tables, executes advanced SQL business queries, and exposes data through interactive multi-page Streamlit web applications and Power BI visual dashboards.
Key Objectives
Extract and explore structured and semi-structured product datasets in JSON and CSV formats.
Address missing values, duplicate entries, and data inconsistencies using subcategory-level statistical imputation.
Clean and transform dataset features using Python and Pandas for downstream integration.
Perform Exploratory Data Analysis (EDA) to evaluate key operational metrics and pricing patterns.
Model relational MySQL tables (flipkart_other_products, category_catalog, and seller_performance) with structured integrity constraints.
Run analytical SQL queries using aggregate functions, subqueries, grouping, joins, and union operations.
Build a multi-page interactive Streamlit dashboard featuring dynamic filtration, CRUD management, and SQL query explorers.
Design Power BI dashboards to highlight key performance indicators, seller metrics, and pricing distribution.
Generate actionable business recommendations for product category optimization and inventory management.
Technical Stack & Domain
Dimension
Technologies & Tools
Domain
E-commerce Analytics & Business Intelligence
Data Processing & EDA
Python, Pandas, NumPy, Seaborn, Matplotlib
Database & SQL Engine
MySQL, PyMySQL, SQLAlchemy, MySQL Workbench
Web Application Engine
Streamlit, streamlit-option-menu, Plotly
Business Intelligence
Power BI

Dataset Architecture & Database Schema
Dataset Repository: Flipkart Product Analytics Dataset
Table 1: flipkart_other_products
Stores comprehensive product details, transformed pricing metrics, ratings, and stock conditions.

Column Name
Data Type
Key Type
Description
product_id
 INT
 Primary Key
Unique product identifier
product_name
 VARCHAR
 None
Standardized title of the product listing
category
 VARCHAR
 None
Primary product category classification
sub_category
 VARCHAR
 None
Specific product sub-category
brand
 VARCHAR
 None
Brand manufacturer name
retail_price
 FLOAT
 None
Original retail price before discounts
discount_price
 FLOAT
 None
Actual selling price after discount application
discount_percentage
 FLOAT
 None
Percentage reduction from retail price
discount_amount
 FLOAT
 None
Absolute currency value discounted
price_difference
 FLOAT
 None
Computed numeric difference between prices
rating
 FLOAT
 None
Average customer product rating (0.0 to 5.0)
num_reviews
 INT
 None
Total count of customer reviews received
seller_name
 VARCHAR
 None
Registered seller or merchant name
stock_status
 VARCHAR
 None
Availability status (In stock, Out of stock, Limited stock)
rating_category
 VARCHAR
 None
Classification grade (Excellent, Good, Average)

Table 2: category_catalog
Contains category listing details and original product target links.

Column Name
Data Type
Key Type
Description
product_id
 INT
 Primary Key
Unique product identifier
product_name
 VARCHAR
 None
Name of the product
brand
 VARCHAR
 None
Brand manufacturer name
retail_price
 FLOAT
 None
Original listed retail price
discount_price
 FLOAT
 None
Discounted selling price
discount_percentage
 FLOAT
 None
Percent discount calculated
discount_amount
 FLOAT
 None
Monetary discount value
rating
 FLOAT
 None
Product customer rating score
review_count
 INT
 None
Total review count
product_url
 TEXT
 None
Directly accessible web URL

Table 3: seller_performance
Dedicated table analyzing merchant listings, cumulative ratings, and stock reliability.

Column Name
Data Type
Key Type
Description
product_id
 INT
 Foreign Key
Associated product listing identifier
product_name
 VARCHAR
 None
Name of listed product
rating
 FLOAT
 None
Seller satisfaction score
review_count
 INT
 None
Total merchant reviews
stock_status
 VARCHAR
 None
Stock state associated with merchant
rating_category
 VARCHAR
 None
Performance group rating
seller_name
 VARCHAR
 None
Registered merchant name

Implementation Workflow
Phase 1: Data Understanding & Preprocessing
Load raw CSV and JSON datasets using Pandas to assess missing values, shape, and structural integrity.
Impute missing retail_price and rating values using subcategory-wise median calculation.
Recalculate derived metrics: discount_amount, discount_percentage, and price_difference.
Assign rating_category values dynamically based on standardized rating thresholds.
Sanitize text fields, correct column names (review_count to num_reviews, seller to seller_name), and eliminate duplicate records.
Save cleaned records to other_products_cleaned.csv.
Phase 2: Database Design & Data Ingestion
Define relational tables in MySQL adhering to data type schemas and primary key constraints.
Ingest cleaned data into MySQL using SQLAlchemy engines and PyMySQL database drivers.
Verify row counts, index constraints, and data integrity across ingested tables.
Phase 3: Analytical SQL Business Queries
Execute target SQL queries covering key operational questions:

Aggregations: Compute total product counts, overall average rating, min/max/average retail prices, and discount statistics.
Filtering & Conditions: Select high-discount items (> 30%) and high-rated items (>= 4.0 rating).
Grouping & Having: Analyze catalog density by subcategory, identifying categories with over 100 listings and brands with over 10 listings.
Advanced Subqueries & Joins: Identify items listed above average discount prices using subqueries; construct seller summary views joined against core product listings.
Unions: Merge product tables using UNION ALL with standardized schemas.
Phase 4: Streamlit Multi-Page Dashboard
The interactive Streamlit app (app.py) provides four main interfaces:

Dashboard Page: Displays key KPI cards, product category distributions, stock availability summaries, and high-level charts.
Data Explorer Page: Enables multi-parameter dynamic filtering across categories, brands, price ranges, and ratings, supported by downloadable filtered CSV exports.
CRUD Operations Page: Form-driven dynamic interface to create, read, update, and remove database records in MySQL.
SQL Query Explorer: Interactive execution engine running predefined business analysis queries directly against MySQL with instant tabular visualization.
Phase 5: Visualizations & Business Insights
Connect Power BI and Seaborn to MySQL database tables.
Construct visual dashboards with KPI cards, bar charts, clustered column charts, donut charts, scatter plots, and interactive slicers.
Assess category density, top-performing brands, rating vs. review relationships, seller inventory levels, and discount distribution trends.
Repository Architecture
t
flipkart-product-analytics/
├── notebooks/
│   └── Flipkart_product_analysis_Dashboard.ipynb
├── sql/
│   ├── projectflipkart.sql
│    ├── app.py
├── requirements.txt
└── README.md


## Setup & Installation Guide

### Step 1: Environment Setup

Clone the repository and create a Python virtual environment:

```bash
git clone https://github.com/username/flipkart-product-analytics.git
cd flipkart-product-analytics

python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
Step 2: Install Dependencies
Install all required Python packages:

pip install -r requirements.txt

Example requirements.txt components:

pandas
numpy
pymysql
sqlalchemy
streamlit
streamlit-option-menu
plotly
seaborn
matplotlib
Step 3: Database Initialization
Ensure MySQL Server is running on your environment.
Execute the initialization scripts to create tables and load data:

mysql -u root -p < sql/schema.sql

Update your database configuration credentials in .env or config.py:
n
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "your_password"
DB_NAME = "projectflipkart"
DB_PORT = 3306


### Step 4: Run Streamlit Web Application

Launch the Streamlit app:

```bash
streamlit run app.py

Access the web interface at http://localhost:8504.

