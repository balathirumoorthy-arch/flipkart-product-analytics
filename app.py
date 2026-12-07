from __future__ import annotations

import os
from typing import Optional, Tuple

import pandas as pd
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError

from dashboard_data import (
    MySQLConfig,
    load_filter_options,
    load_products,
    mysql_config_from_env,
    quote_table_name,
)


st.set_page_config(
    page_title="Flipkart Product Intelligence",
    page_icon="🛍️",
    layout="wide",
)

TABLE_NAME = os.getenv("MYSQL_TABLE", "flipkart_other_products").strip()
SOURCE_CSV = "CSV preview"
SOURCE_MYSQL = "MySQL (live)"


def _format_rupees(value: float) -> str:
    return f"₹{value:,.0f}"


def _current_data() -> pd.DataFrame:
    return st.session_state["products"]


def _reset_subcategory_filter() -> None:
    st.session_state["sub_category_filter"] = []


def _draw_products(
    frame: pd.DataFrame,
    limit: int = 500,
    download_key: str = "products",
) -> None:
    if frame.empty:
        st.info("No products match the current filters.")
        return
    columns = {
        "retail_price": st.column_config.NumberColumn(
            "Retail price", format="₹%.2f"
        ),
        "discount_price": st.column_config.NumberColumn(
            "Discount price", format="₹%.2f"
        ),
        "discount_percentage": st.column_config.NumberColumn(
            "Discount", format="%.1f%%"
        ),
        "rating": st.column_config.NumberColumn("Rating", format="%.1f"),
        "num_reviews": st.column_config.NumberColumn("Reviews", format="%d"),
    }
    st.dataframe(
        frame.head(limit),
        hide_index=True,
        width="stretch",
        column_config=columns,
    )
    if len(frame) > limit:
        st.caption(
            f"Showing the first {limit:,} of {len(frame):,} filtered rows. "
            "Download the complete result below."
        )
    st.download_button(
        "Download filtered products as CSV",
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name="flipkart_filtered_products.csv",
        mime="text/csv",
        key=f"download-{download_key}",
    )


def _draw_donut(frame: pd.DataFrame, column: str, title: str) -> None:
    st.subheader(title)
    if column not in frame.columns:
        st.info(f"{title} is unavailable in this data source.")
        return
    counts = (
        frame[column]
        .fillna("Unknown")
        .astype(str)
        .value_counts()
        .rename_axis("group")
        .reset_index(name="products")
    )
    if counts.empty:
        st.info("No products match the current filters.")
        return
    st.vega_lite_chart(
        counts,
        {
            "mark": {"type": "arc", "innerRadius": 60, "tooltip": True},
            "encoding": {
                "theta": {"field": "products", "type": "quantitative"},
                "color": {"field": "group", "type": "nominal", "title": column},
                "tooltip": [
                    {"field": "group", "type": "nominal", "title": column},
                    {"field": "products", "type": "quantitative", "title": "Products"},
                ],
            },
            "view": {"stroke": None},
        },
        width="stretch",
    )


def overview_page() -> None:
    frame = _current_data()
    st.title("Flipkart Product Intelligence")
    st.caption(
        "A live, filterable view of product listings, pricing, discounts, brands, "
        "and sellers."
    )
    if frame.empty:
        st.info("No products match the current filters. Adjust the sidebar filters.")
        return

    products, ratings, discounts, sellers = st.columns(4)
    products.metric("Products", f"{len(frame):,}")
    ratings.metric("Average rating", f"{frame['rating'].mean():.2f} / 5")
    discounts.metric(
        "Average discount", f"{frame['discount_percentage'].mean():.1f}%"
    )
    sellers.metric("Active sellers", f"{frame['seller_name'].nunique():,}")

    category_summary = (
        frame.groupby("category", dropna=False)
        .agg(
            Listings=("product_id", "count"),
            Average_rating=("rating", "mean"),
            Average_discount=("discount_percentage", "mean"),
        )
        .sort_values("Listings", ascending=False)
        .head(12)
        .reset_index()
    )
    left, right = st.columns(2)
    with left:
        st.subheader("Listings by category")
        st.bar_chart(category_summary, x="category", y="Listings", width="stretch")
    with right:
        st.subheader("Average discount by category")
        discount_summary = category_summary.sort_values(
            "Average_discount", ascending=False
        )
        st.bar_chart(
            discount_summary,
            x="category",
            y="Average_discount",
            width="stretch",
        )

    st.subheader("Business insights")
    most_listed = category_summary.iloc[0]
    best_rated = (
        frame.groupby("brand")["rating"]
        .mean()
        .dropna()
        .sort_values(ascending=False)
    )
    high_discount_count = int((frame["discount_percentage"] >= 30).sum())
    insight_columns = st.columns(3)
    insight_columns[0].write(
        f"**Largest category:** {most_listed['category']} "
        f"({int(most_listed['Listings']):,} listings)."
    )
    if not best_rated.empty:
        insight_columns[1].write(
            f"**Highest average brand rating:** {best_rated.index[0]} "
            f"({best_rated.iloc[0]:.2f} / 5)."
        )
    insight_columns[2].write(
        f"**High-discount listings:** {high_discount_count:,} at 30% or more."
    )

    st.subheader("Product distribution")
    stock_chart, rating_chart = st.columns(2)
    with stock_chart:
        _draw_donut(frame, "stock_status", "Products by stock status")
    with rating_chart:
        _draw_donut(frame, "rating_category", "Products by rating category")

    st.subheader("Ratings and review activity")
    scatter_data = frame.dropna(subset=["rating", "num_reviews"])
    if scatter_data.empty:
        st.info("No rating and review data is available for this selection.")
    else:
        if len(scatter_data) > 5000:
            scatter_data = scatter_data.sample(n=5000, random_state=42)
            st.caption("Showing a consistent sample of 5,000 filtered products.")
        st.scatter_chart(
            scatter_data,
            x="rating",
            y="num_reviews",
            color="category",
            width="stretch",
        )


def products_page() -> None:
    frame = _current_data()
    st.title("Product analysis")
    st.caption("Browse individual listings and export the filtered result.")
    if frame.empty:
        st.info("No products match the current filters.")
        return
    top_rated = frame.sort_values(
        ["rating", "num_reviews"], ascending=[False, False]
    ).head(10)
    highest_discounts = frame.sort_values(
        "discount_percentage", ascending=False
    ).head(10)
    top_rated_column, discount_column = st.columns(2)
    with top_rated_column:
        st.subheader("Top-rated products")
        _draw_products(top_rated, limit=10, download_key="top-rated")
    with discount_column:
        st.subheader("Highest-discount products")
        _draw_products(highest_discounts, limit=10, download_key="highest-discount")
    st.subheader("All filtered products")
    _draw_products(frame, download_key="all-filtered")


def categories_page() -> None:
    frame = _current_data()
    st.title("Category analysis")
    if frame.empty:
        st.info("No products match the current filters.")
        return
    summary = (
        frame.groupby(["category", "sub_category"], dropna=False)
        .agg(
            Listings=("product_id", "count"),
            Average_rating=("rating", "mean"),
            Average_discount=("discount_percentage", "mean"),
            Average_price=("retail_price", "mean"),
        )
        .sort_values("Listings", ascending=False)
        .reset_index()
    )
    st.bar_chart(
        summary.head(20),
        x="sub_category",
        y="Listings",
        color="category",
        width="stretch",
    )
    st.dataframe(summary, hide_index=True, width="stretch")


def brands_page() -> None:
    frame = _current_data()
    st.title("Brand analysis")
    if frame.empty:
        st.info("No products match the current filters.")
        return
    summary = (
        frame.groupby("brand", dropna=False)
        .agg(
            Listings=("product_id", "count"),
            Average_rating=("rating", "mean"),
            Average_discount=("discount_percentage", "mean"),
            Average_price=("retail_price", "mean"),
        )
        .sort_values("Listings", ascending=False)
        .reset_index()
    )
    st.bar_chart(
        summary.head(20), x="brand", y="Listings", width="stretch"
    )
    st.dataframe(summary, hide_index=True, width="stretch")


def pricing_page() -> None:
    frame = _current_data()
    st.title("Pricing analysis")
    prices = frame["retail_price"].dropna()
    discount_prices = frame["discount_price"].dropna()
    if prices.empty:
        st.info("No price data is available for the current filters.")
        return

    minimum, median, maximum = st.columns(3)
    minimum.metric("Lowest retail price", _format_rupees(prices.min()))
    median.metric("Median retail price", _format_rupees(prices.median()))
    maximum.metric("Highest retail price", _format_rupees(prices.max()))
    if not discount_prices.empty:
        st.metric("Average selling price", _format_rupees(discount_prices.mean()))

    price_bands = pd.cut(prices, bins=8, duplicates="drop")
    distribution = (
        price_bands.value_counts(sort=False)
        .rename_axis("Price band")
        .reset_index(name="Listings")
    )
    distribution["Price band"] = distribution["Price band"].astype(str)
    st.subheader("Listings by retail-price band")
    st.bar_chart(distribution, x="Price band", y="Listings", width="stretch")


def discounts_page() -> None:
    frame = _current_data()
    st.title("Discount analysis")
    if frame.empty:
        st.info("No products match the current filters.")
        return
    discounts = frame["discount_percentage"].dropna()
    average_discount, high_discount, savings = st.columns(3)
    average_discount.metric("Average discount", f"{discounts.mean():.1f}%")
    high_discount.metric("Listings at 30%+", f"{int((discounts >= 30).sum()):,}")
    savings.metric(
        "Average listed savings",
        _format_rupees((frame["retail_price"] - frame["discount_price"]).mean()),
    )

    bands = pd.cut(discounts, bins=8, duplicates="drop")
    distribution = (
        bands.value_counts(sort=False)
        .rename_axis("Discount band")
        .reset_index(name="Listings")
    )
    distribution["Discount band"] = distribution["Discount band"].astype(str)
    st.subheader("Discount distribution")
    st.bar_chart(distribution, x="Discount band", y="Listings", width="stretch")
    st.subheader("Best current discounts")
    _draw_products(
        frame.sort_values("discount_percentage", ascending=False).head(20),
        limit=20,
        download_key="discount-analysis",
    )


def sellers_page() -> None:
    frame = _current_data()
    st.title("Seller analysis")
    if frame.empty:
        st.info("No products match the current filters.")
        return
    aggregations = {
        "Listings": ("product_id", "count"),
        "Average_rating": ("rating", "mean"),
        "Total_reviews": ("num_reviews", "sum"),
    }
    if "stock_status" in frame.columns:
        in_stock = frame.assign(
            _in_stock=frame["stock_status"].astype(str).str.casefold().eq("in stock")
        )
        summary = in_stock.groupby("seller_name", dropna=False).agg(
            **aggregations, In_stock=("_in_stock", "sum")
        )
        summary["In_stock_pct"] = (
            summary["In_stock"] / summary["Listings"] * 100
        )
    else:
        summary = frame.groupby("seller_name", dropna=False).agg(**aggregations)
    summary = summary.sort_values("Listings", ascending=False).reset_index()
    st.bar_chart(
        summary.head(20), x="seller_name", y="Listings", width="stretch"
    )
    st.dataframe(summary, hide_index=True, width="stretch")


def sql_page() -> None:
    frame = _current_data()
    st.title("SQL query results")
    query = st.session_state["current_query"]
    parameters = st.session_state["query_parameters"]
    source = st.session_state["data_source"]
    st.caption(
        "The result below uses the active sidebar filters. "
        + ("Query is executed against MySQL." if source == SOURCE_MYSQL else
           "CSV preview is active; the SQL is shown as a parameterized preview.")
    )
    st.code(query, language="sql")
    if parameters:
        st.code(
            pd.Series(parameters).to_json(indent=2),
            language="json",
        )
    st.metric("Rows returned", f"{len(frame):,}")
    _draw_products(frame)


def _range_filter(
    label: str,
    bounds: Tuple[float, float],
    key: str,
    number_format: str,
) -> Tuple[float, float]:
    lower, upper = bounds
    if lower == upper:
        st.sidebar.caption(f"{label}: {lower:,.2f} (only value)")
        return lower, upper
    step = max((upper - lower) / 100, 0.01)
    return st.sidebar.slider(
        label,
        min_value=float(lower),
        max_value=float(upper),
        value=(float(lower), float(upper)),
        step=float(step),
        format=number_format,
        key=key,
    )


def main() -> None:
    st.sidebar.title("Explore products")
    try:
        config: Optional[MySQLConfig] = mysql_config_from_env()
    except ValueError as exc:
        config = None
        st.sidebar.error(str(exc))

    sources = [SOURCE_CSV]
    if config is not None:
        sources.insert(0, SOURCE_MYSQL)
    default_source = SOURCE_MYSQL if config is not None else SOURCE_CSV
    source = st.sidebar.selectbox(
        "Data source",
        options=sources,
        index=sources.index(default_source),
    )
    if source == SOURCE_CSV:
        st.sidebar.info(
            "Local CSV preview. Set MYSQL_HOST, MYSQL_USER, and MYSQL_PASSWORD "
            "to enable live MySQL queries."
        )
    else:
        st.sidebar.success(
            f"MySQL source selected: {config.database}.{TABLE_NAME}"
        )

    if st.sidebar.button("Refresh data now", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    if source == SOURCE_MYSQL:
        try:
            quote_table_name(TABLE_NAME)
        except ValueError as exc:
            st.error(str(exc))
            st.stop()

    try:
        options, bounds = load_filter_options(
            source, TABLE_NAME, config, tuple()
        )
    except (SQLAlchemyError, ValueError, FileNotFoundError, pd.errors.ParserError) as exc:
        st.error(f"Could not load filter options: {exc}")
        st.stop()

    categories = tuple(
        st.sidebar.multiselect(
            "Category",
            options["category"],
            key="category_filter",
            on_change=_reset_subcategory_filter,
        )
    )
    try:
        options, bounds = load_filter_options(
            source, TABLE_NAME, config, categories
        )
    except (SQLAlchemyError, ValueError, FileNotFoundError, pd.errors.ParserError) as exc:
        st.error(f"Could not load sub-category options: {exc}")
        st.stop()

    sub_categories = tuple(
        st.sidebar.multiselect(
            "Sub-category", options["sub_category"], key="sub_category_filter"
        )
    )
    brands = tuple(
        st.sidebar.multiselect("Brand", options["brand"], key="brand_filter")
    )
    sellers = tuple(
        st.sidebar.multiselect("Seller", options["seller_name"], key="seller_filter")
    )
    stock_statuses = tuple(
        st.sidebar.multiselect(
            "Stock status", options["stock_status"], key="stock_status_filter"
        )
    )
    rating_range = _range_filter(
        "Rating", bounds["rating"], "rating_range", "%.1f"
    )
    price_range = _range_filter(
        "Retail price (₹)", bounds["retail_price"], "price_range", "₹%.0f"
    )
    discount_range = _range_filter(
        "Discount (%)",
        bounds["discount_percentage"],
        "discount_range",
        "%.1f",
    )

    try:
        frame, query, parameters = load_products(
            source,
            TABLE_NAME,
            config,
            categories,
            sub_categories,
            brands,
            sellers,
            rating_range,
            price_range,
            discount_range,
            stock_statuses,
        )
    except (SQLAlchemyError, ValueError, FileNotFoundError, pd.errors.ParserError) as exc:
        st.error(f"Could not load product data: {exc}")
        st.stop()

    st.session_state["products"] = frame
    st.session_state["current_query"] = query
    st.session_state["query_parameters"] = parameters
    st.session_state["data_source"] = source

    st.sidebar.caption(f"{len(frame):,} products match the selected filters.")
    st.sidebar.caption("MySQL results are cached for up to 30 seconds.")

    overview = st.Page(overview_page, title="Overview", icon=":material/dashboard:", default=True)
    products = st.Page(products_page, title="Products", icon=":material/inventory_2:")
    categories_page_entry = st.Page(
        categories_page, title="Categories", icon=":material/category:"
    )
    brands = st.Page(brands_page, title="Brands", icon=":material/loyalty:")
    pricing = st.Page(pricing_page, title="Pricing", icon=":material/payments:")
    discounts = st.Page(discounts_page, title="Discounts", icon=":material/sell:")
    sellers = st.Page(sellers_page, title="Sellers", icon=":material/storefront:")
    sql_results = st.Page(sql_page, title="SQL results", icon=":material/database:")

    page = st.navigation(
        {
            "Dashboard": [overview],
            "Analysis": [
                products,
                categories_page_entry,
                brands,
                pricing,
                discounts,
                sellers,
            ],
            "Data": [sql_results],
        },
        position="sidebar",
    )
    page.run()


if __name__ == "__main__":
    main()
