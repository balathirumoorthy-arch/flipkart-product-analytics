# **Flipkart Product Analytics & Business Intelligence Dashboard**

E-commerce platforms continuously process high-volume product, pricing, customer rating, and seller data. Raw data stored in scattered JSON files, CSV formats, or database tables poses challenges for business teams evaluating product performance, customer satisfaction, pricing strategies, and marketplace trends.

This project implements an end-to-end data engineering and analytics pipeline leveraging the Flipkart Product Dataset. It processes raw datasets using Python and Pandas, stores cleaned data in relational MySQL database tables, executes advanced SQL business queries, and exposes data through interactive multi-page Streamlit web applications and Power BI visual dashboards.

# **Key Objectives**

* Extract and explore structured and semi-structured product datasets in JSON and CSV formats.  
* Address missing values, duplicate entries, and data inconsistencies using subcategory-level statistical imputation.  
* Clean and transform dataset features using Python and Pandas for downstream integration.  
* Perform Exploratory Data Analysis (EDA) to evaluate key operational metrics and pricing patterns.  
* Model relational MySQL tables (`flipkart_other_products`, `category_catalog`, and `seller_performance`) with structured integrity constraints.  
* Run analytical SQL queries using aggregate functions, subqueries, grouping, joins, and union operations.  
* Build a multi-page interactive Streamlit dashboard featuring dynamic filtration

# **Technical Stack & Domain**

| Dimension | Technologies & Tools |
| :---- | :---- |
| **Domain** | E-commerce Analytics & Business Intelligence |
| **Data Processing & EDA** | Python, Pandas, NumPy, Seaborn, Matplotlib |
| **Database & SQL Engine** | MySQL, PyMySQL, SQLAlchemy, MySQL Workbench |
| **Web Application Engine** | Streamlit, `streamlit-option-menu`, Plotly |

# **Implementation Workflow**

## **Phase 1: Data Understanding & Preprocessing**

* Load raw CSV and JSON datasets using Pandas to assess missing values, shape, and structural integrity.  
* Impute missing `retail_price` and `rating` values using subcategory-wise median calculation.  
* Recalculate derived metrics: `discount_amount`, `discount_percentage`, and `price_difference`.  
* Assign `rating_category` values dynamically based on standardized rating thresholds.  
* Sanitize text fields, correct column names (`review_count` to `num_reviews`, `seller` to `seller_name`), and eliminate duplicate records.  
* Save cleaned records to `other_products_cleaned.csv`.

## **Phase 2: Database Design & Data Ingestion**

* Define relational tables in MySQL adhering to data type schemas and primary key constraints.  
* Ingest cleaned data into MySQL using SQLAlchemy engines and PyMySQL database drivers.  
* Verify row counts, index constraints, and data integrity across ingested tables.

## **Phase 3: Analytical SQL Business Queries**

Execute target SQL queries covering key operational questions:

* Aggregations: Compute total product counts, overall average rating, min/max/average retail prices, and discount statistics.  
* Filtering & Conditions: Select high-discount items (\> 30%) and high-rated items (\>= 4.0 rating).  
* Grouping & Having: Analyze catalog density by subcategory, identifying categories with over 100 listings and brands with over 10 listings.  
* Advanced Subqueries & Joins: Identify items listed above average discount prices using subqueries; construct seller summary views joined against core product listings.  
* Unions: Merge product tables using `UNION ALL` with standardized schemas.

## **Phase 4: Streamlit Multi-Page Dashboard**

The interactive Streamlit app (`app.py`) provides four main interfaces:

* **Dashboard Page:** Displays key KPI cards, product category distributions, stock availability summaries, and high-level charts.  
* **Data Explorer Page:** Enables multi-parameter dynamic filtering across categories, brands, price ranges, and ratings, supported by downloadable filtered CSV exports.  
* **SQL Query Explorer:** Interactive execution engine running predefined business analysis queries directly against MySQL with instant tabular visualization.

# **Repository Architecture**
* 📁 **notebooks/**
  * [Flipkart_product_analysis_Dashboard.ipynb](https://github.com/balathirumoorthy-arch/flipkart-product-analytics/blob/main/notebooks/Flipkart_product_analysis_Dashboard.ipynb)
* 📁 **sql/**
  * [projectflipkart.sql](https://github.com/balathirumoorthy-arch/flipkart-product-analytics/blob/main/sql/projectflipkart.sql)
* 📁 **python/**
  * [app.py](https://github.com/balathirumoorthy-arch/flipkart-product-analytics/blob/main/python/app.py)
* 📄 `README.md`(https://github.com/balathirumoorthy-arch/flipkart-product-analytics/edit/main/README.md)
## Setup & Installation Guide

### Step 1: Environment Setup

Clone the repository and create a Python virtual environment:

```bash
git clone https://github.com/username/flipkart-product-analytics.git
cd flipkart-product-analytics

python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
````

## **Step 2: Install Dependencies**

Install all required Python packages:

```
pip install -r requirements.txt
```

Example requirements.txt components:

* `pandas`  
* `numpy`  
* `pymysql`  
* `sqlalchemy`  
* `streamlit`  
* `streamlit-option-menu`  
* `plotly`  
* `seaborn`  
* `matplotlib`

## **Step 3: Database Initialization**

1. Ensure MySQL Server is running on your environment.  
2. Execute the initialization scripts to create tables and load data:

```
mysql -u root -p < sql/schema.sql
```

3. Update your database configuration credentials in `.env` or `config.py`:

n  
DB\_HOST \= "localhost"  
DB\_USER \= "root"  
DB\_PASSWORD \= "your\_password"  
DB\_NAME \= "projectflipkart"  
DB\_PORT \= 3306

````

### Step 4: Run Streamlit Web Application

Launch the Streamlit app:

```bash
streamlit run app.py
````

Access the web interface at `http://localhost:8504`.  
 
