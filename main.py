
from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from config.database import Base, engine, get_db
from models.customer_model import Customer
from models.order_model import Order
from schemas.customer_schema import CustomerCreate, CustomerResponse
from schemas.order_schema import OrderCreate, OrderResponse
from services import customer_service, order_service
from config.logger import loggery


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Customer and Order Management API",
    description="FastAPI with MySQL",
    version="1.0.0"
)


@app.get("/", tags=["application"])
def home():
    return {
        "message": "Customer and Order Management System"
    }


# CUSTOMER MANAGEMENT

@app.post(
    "/customers",
    response_model=CustomerResponse,
    status_code=201,
    tags=["Customers"]
)
def create_customer(request: CustomerCreate, db: Session = Depends(get_db)):
    customer = customer_service.create_customer(request, db)
    return CustomerResponse.model_validate(customer)


@app.get(
    "/customers",
    response_model=list[CustomerResponse],
    tags=["Customers"]
)
def get_all_customers(db: Session = Depends(get_db)):
    customers = customer_service.get_all_customers(db)
    return [
        CustomerResponse.model_validate(customer)
        for customer in customers
    ]


@app.get(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
    tags=["Customers"]
)
def get_customer_by_id(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.get_customer_by_id(db, customer_id)


@app.put(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
    tags=["Customers"]
)
def update_customer(
    customer_id: int,
    request: CustomerCreate,
    db: Session = Depends(get_db)
):
    return customer_service.update_customer(customer_id, request, db)


@app.delete(
    "/customers/{customer_id}",
    tags=["Customers"]
)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    return customer_service.delete_customer(customer_id, db)


# ORDER MANAGEMENT

@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=201,
    tags=["Orders"]
)
def create_order(request: OrderCreate, db: Session = Depends(get_db)):
    return order_service.create_order(db, request)


# STATIC ORDER ROUTES MUST COME BEFORE /orders/{order_id}

@app.get(
    "/orders/search",
    response_model=list[OrderResponse],
    tags=["Orders"]
)
def search_orders(
    min_amount: float,
    max_amount: float,
    db: Session = Depends(get_db)
):
    return order_service.search_orders(db, min_amount, max_amount)


@app.get(
    "/orders/filter",
    response_model=list[OrderResponse],
    tags=["Orders"]
)
def filter_orders(
    customer_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    return order_service.filter_orders(db, customer_id, status)


@app.get(
    "/orders/top",
    response_model=list[OrderResponse],
    tags=["Orders"]
)
def get_top_orders(
    limit: int = 3,
    db: Session = Depends(get_db)
):
    return order_service.get_top_orders(db, limit)


@app.get(
    "/orders",
    response_model=list[OrderResponse],
    tags=["Orders"]
)
def get_all_orders(db: Session = Depends(get_db)):
    return order_service.get_all_orders(db)


@app.get(
    "/orders/{order_id}",
    response_model=OrderResponse,
    tags=["Orders"]
)
def get_order_by_id(order_id: int, db: Session = Depends(get_db)):
    return order_service.get_order_by_id(db, order_id)


@app.put(
    "/orders/{order_id}",
    response_model=OrderResponse,
    tags=["Orders"]
)
def update_order(
    order_id: int,
    request: OrderCreate,
    db: Session = Depends(get_db)
):
    return order_service.update_order(order_id, request, db)


@app.delete(
    "/orders/{order_id}",
    tags=["Orders"]
)
def delete_order(order_id: int, db: Session = Depends(get_db)):
    return order_service.delete_order(order_id, db)


# CUSTOMER SUMMARY

@app.get(
    "/customers/{customer_id}/summary",
    tags=["Customers"]
)
def get_customer_summary(
    customer_id: int,
    db: Session = Depends(get_db)
):
    return customer_service.get_customer_summary(customer_id, db)
