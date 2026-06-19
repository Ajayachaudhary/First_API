from fastapi import APIRouter, Depends, HTTPException # APIRouter : groups related routes together, Depends tells fastapi to run get_db() before the route
from sqlalchemy import select # builds a SELECT query 
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import (
    OrderFilterRequest,
    OrderListResponse,
    OrderResponse,
    OrderSummaryResponse,
)
from src.core.database import get_db
from src.core.models import Order
from src.sales_analysis.analyzer import compute_summary, get_order_records

router = APIRouter(prefix="/api", tags=["orders"])


# async def _query_orders(filter: OrderFilterRequest, db: AsyncSession) -> list[Order]:
#     query = select(Order)

#     if filter.year is not None:
#         query = query.where(Order.year == filter.year)
#     if filter.month is not None:
#         query = query.where(Order.month == filter.month)
#     if filter.quarter:
#         query = query.where(Order.quarter == filter.quarter)
#     if filter.category:
#         query = query.where(Order.category == filter.category)
#     if filter.order_status:
#         query = query.where(Order.order_status == filter.order_status)
#     if filter.payment_method:
#         query = query.where(Order.payment_method == filter.payment_method)

#     query = query.order_by(Order.order_date.desc()).limit(filter.limit)
#     result = await db.execute(query)
#     return result.scalars().all()


# @router.get("/", response_model=OrderListResponse)
# async def list_orders(
#     filter: OrderFilterRequest = Depends(),
#     db: AsyncSession = Depends(get_db),
# ) -> OrderListResponse:
#     rows = await _query_orders(filter, db)
#     return {
#         "count": len(rows),
#         "orders": rows,
#     }


# @router.get("/summary", response_model=OrderSummaryResponse)
# async def order_summary(
#     filter: OrderFilterRequest = Depends(),
#     db: AsyncSession = Depends(get_db),
# ) -> OrderSummaryResponse:
#     rows = await _query_orders(filter, db)
#     return compute_summary(rows)


# @router.get("/{order_id}", response_model=OrderResponse)
# async def get_order(
#     order_id: str,
#     db: AsyncSession = Depends(get_db),
# ) -> OrderResponse:
#     query = select(Order).where(Order.order_id == order_id)
#     result = await db.execute(query)
#     order = result.scalars().first()
#     if order is None:
#         raise HTTPException(status_code=404, detail="Order not found")
#     return order

def apply_filters(query, filters: OrderFilterRequest):
    #Applpies the cllient's filters to the SQLAlchemy query

    if filters.year:
        query = query.where(Order.year == filters.year)

    if filters.month:
        query = query.where(Order.month == filters.month)

    if filters.quarter:
        query = query.where(Order.quarter == filters.quarter)

    if filters.category:
        query = query.where(Order.category == filters.category)

    if filters.order_status:
        query = query.where(Order.order_status == filters.order_status)

    return query


@router.get("/orders", response_model = OrderListResponse, summary = "Get a filtered list of orders",)
async def get_orders( filter: OrderFilterRequest = Depends(), session: AsyncSession = Depends(get_db),):

    query = select(Order) # builds the base query ( SELECT * FROM orders)

    query = apply_filters(query, filter) 

    query = query.limit(filter.limit) 

    result = await session.execute(query)
    rows = result.scalars().all() # converts the result to a list of Order objects


    if not rows:
        raise HTTPException(status_code = 404, detail = "No orders found matching the filters")
    
    records = get_order_records(rows) # converts list of Order objects to list of dicts for OrderResponse

    return OrderListResponse(
        count = len(records),
        orders = [OrderResponse(**r) for r in records],

    )



@router.get("/orders/summary", response_model = OrderSummaryResponse, summary = "Get aggregated summary",)
async def get_summary( filter: OrderFilterRequest = Depends(), session: AsyncSession = Depends(get_db),):

    query = select(Order) 
    query = apply_filters(query, filter)
    query = query.limit(filter.limit)

    result = await session.execute(query)
    rows = result.scalars().all()

    if not rows:
        raise HTTPException(status_code = 404, detail = "No orders found matching filters")
    
    summary = compute_summary(rows) 

    return OrderSummaryResponse(**summary)


@router.get("/health", summary = "Health check")
async def health_check() ->dict:
    # returns 200 ok so we can verify the server is running 
    
    return {"status": "ok"}


