import pandas as pd
from typing import Any


def build_dataframe(rows: list[Any]) -> pd.DataFrame:
    """Convert list of SQLAlchemy objects to a pandas DataFrame."""
    
    return pd.DataFrame([{
        "order_id": row.order_id,
        "customer_id": row.customer_id,
        "order_date": str(row.order_date),
        "delivery_date": str(row.delivery_date),
        "year": row.year,
        "month": row.month,
        "quarter": row.quarter,
        "product_name": row.product_name,
        "category": row.category,
        "total_amount_usd": float(row.total_amount_usd or 0),
        "discount_pct": float(row.discount_pct or 0),
        "order_status": row.order_status,
        "payment_method": row.payment_method,
        "delivery_days": row.delivery_days,
        "customer_rating": float(row.customer_rating),
        "returned": int(row.returned or 0),
        "is_repeat_customer": int(row.is_repeat_customer or 0),
    } for row in rows])


def compute_summary(rows: list[Any]) -> dict:
    """ Takes a list of Order rows and returns aggregated stats"""
    if not rows:
        # return zeros if no rows matched the filter
        return {
            "total_orders": 0,
            "total_revenue": 0.0,
            "average_order_value": 0.0,
            "average_rating": 0.0
        }
    
    df = build_dataframe(rows)

    return {
        "total_orders": len(df), # count of all rows
        "total_revenue": round(df["total_amount_usd"].sum(), 2), # sum of the total_amount_usd column
        "average_order_value": round(df["total_amount_usd"].mean(), 2), # average of the total_amount_usd column
        "average_rating": round(df["customer_rating"].mean(), 2), # average of the customer_rating column
        "total_returned": int(df["returned"].sum()) # sum of the returned column
    }


def get_order_records(rows: list[Any]) -> list[dict]:
    """Takes a list of Order rows and converts them into list of dicts for OrderResponse."""
    if not rows:
        return []
    

    df = build_dataframe(rows) # convert to DataFrame so we can use pandas for any processing

    return df.to_dict(orient="records")