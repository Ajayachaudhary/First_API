# This file is the Python mirror of the "table" in your database.

from sqlalchemy import Column, Integer, String, Date, Float, Numeric, SmallInteger
from src.core.database import Base

class Order(Base):
    __tablename__ = "orders" # must match the name of the table in your database

    order_id = Column(String(20), primary_key = True)
    customer_id = Column(String(20))
    order_date = Column(Date)
    delivery_date = Column(Date)
    year = Column(Integer)
    month = Column(Integer)
    quarter = Column(String(5))

    product_name = Column(String(150))
    category = Column(String(100))

    total_amount_usd = Column(Numeric(10, 2))
    discount_pct = Column(Numeric(5, 2))

    order_status = Column(String(20))
    payment_method = Column(String(50))
    delivery_days = Column(Integer)

    customer_rating = Column(Numeric(3, 1), nullable=True)
    returned = Column(SmallInteger)

    is_repeat_customer = Column(SmallInteger)