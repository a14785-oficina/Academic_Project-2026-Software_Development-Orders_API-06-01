from fastapi import APIRouter, Depends, HTTPException
from models import Order, db
from sqlalchemy.orm import sessionmaker
from dependencies import get_session
from schemas import OrderSchema

orders_router = APIRouter(prefix="/orders", tags=["orders"])


@orders_router.get("/")  # http://127.0.0.1:8000/orders/
async def index():
    return {"message": "Orders router begins here"}


@orders_router.post("/register_order")  # http://127.0.0.1:8000/orders/register_order
async def create_order(order_schema: OrderSchema, session=Depends(get_session)):
    new_order = Order(order_schema.user_id)
    session.add(new_order)
    session.commit()
    session.close()
    return {"message": "Order created with success", "status_code": 201}
