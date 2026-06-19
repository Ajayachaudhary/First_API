from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import pandas as pd
import plotly.express as px

from src.api.schemas import (
    OrderFilterRequest,
)

from src.api.routes import apply_filters
from src.core.database import get_db
from src.core.models import Order
from src.sales_analysis.analyzer import build_dataframe

router = APIRouter(prefix="/api", tags=["visualizations"])


@router.get("/visualizations", response_class=HTMLResponse)
async def visualizations(filter: OrderFilterRequest = Depends(),session: AsyncSession = Depends(get_db)):
    """Query orders and return an HTML page with Plotly charts."""
    query = select(Order)
    query = apply_filters(query, filter)
    result = await session.execute(query)
    rows = result.scalars().all()

    if not rows:
        return HTMLResponse("<h3>No orders found</h3>")

    df = build_dataframe(rows)
    # ensure order_date is datetime
    df["order_date"] = pd.to_datetime(df["order_date"]) # enusre order_date is in proper datetime format

    # Monthly aggregates
    df_month = (
        df.groupby(df["order_date"].dt.to_period("M"))
        .agg(total_revenue=("total_amount_usd", "sum"), orders=("order_id", "count"))
        .reset_index()
    )
    df_month["order_date"] = df_month["order_date"].dt.to_timestamp()

    fig1 = px.bar(df_month, x="order_date", y="total_revenue", title="Monthly Revenue")
    fig2 = px.line(df_month, x="order_date", y="orders", title="Orders per Month")
    fig3 = px.pie(df, names="category", title="Orders by Category")
    fig4 = px.histogram(df, x="customer_rating", nbins=10, title="Customer Rating Distribution")

    # html_parts = [
    #     fig.to_html(full_html=False, include_plotlyjs='cdn') for fig in (fig1, fig2, fig3, fig4)
    # ]

    for fig in (fig1, fig2, fig3, fig4):    
        fig.update_layout(autosize = True, height = 500)

     
    html_parts = []
    for i, fig in enumerate((fig1,fig2,fig3,fig4)):
        html_parts.append(
            fig.to_html(full_html = False, include_plotlyjs = True if i == 0 else False)
        )

    page = (
    "<html><head><title>Order Visualizations</title>"
    "<style>"
    ".plotly-graph-div { width: 100% !important; }"
    ".grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }"
    "</style>"
    "</head>"
    "<body><h1>Order Visualizations</h1>"
    "<div class='grid'>"
    + html_parts[0] + html_parts[1] +
    "</div>"
    "<div class='grid'>"
    + html_parts[2] + html_parts[3] +
    "</div>"
    "</body></html>"
    )


    return HTMLResponse(page)
