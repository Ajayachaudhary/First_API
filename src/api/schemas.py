# Defines what data API accepts and returns, and how it is validated.

from pydantic import BaseModel
from pydantic.config import ConfigDict
from datetime import date 
from typing import Optional # Optional[X] means the field can be X or none


# Request Schemas
# Request from the client, and can send none, some or all fields.
class OrderFilterRequest(BaseModel):
    
    year: Optional[int] = None
    month: Optional[int] = None
    quarter: Optional[str] = None
    category: Optional[str] = None
    order_status: Optional[str] = None
    payment_method: Optional[str] = None
    limit: int = 10000  # how many rows to return maximum


# Response Schemas
# return one order record
class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True) # allows to create this model from an Order SQLAlchemy object
    order_id: str
    customer_id: str
    order_date: date
    delivery_date: date
    year: int
    month: int
    quarter: str
    product_name: str
    category: str
    total_amount_usd: float
    discount_pct: float
    order_status: str
    payment_method: str
    delivery_days: int
    customer_rating: Optional[float] = None
    returned: int
    is_repeat_customer: int



# return a list of orders
class OrderListResponse(BaseModel):

    count: int
    orders: list[OrderResponse]



# aggregatedd analytics result
class OrderSummaryResponse(BaseModel):
    
    total_orders: int
    total_revenue: float
    average_order_value: float
    average_rating: float
    total_returned: int

