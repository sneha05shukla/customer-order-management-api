
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from schemas.order_schema import OrderCreate
from models.order_model import Order
from services.customer_service import get_customer_by_id
from config.logger import loggery


# CREATE ORDER
def create_order(db: Session, request: OrderCreate):
    try:
        customer = get_customer_by_id(db, request.customer_id)

        if customer.status != "Active":
            raise HTTPException(
                status_code=400,
                detail="Cannot assign order to an inactive customer"
            )

        order = Order(
            order_reference=request.order_reference,
            order_amount=request.order_amount,
            payment_method=request.payment_method,
            customer_id=request.customer_id,
            status=request.status
        )

        db.add(order)
        db.commit()
        db.refresh(order)

        loggery.info(f"Order created: {order.order_id}")
        return order

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Order data conflict"
        )

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating order"
        )


# GET ALL ORDERS
def get_all_orders(db: Session):
    return db.query(Order).all()


# GET ORDER BY ID
def get_order_by_id(db: Session, order_id: int):
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


# GET ORDERS BY CUSTOMER
def get_orders_by_customer(customer_id: int, db: Session):
    get_customer_by_id(db, customer_id)

    return db.query(Order).filter(
        Order.customer_id == customer_id
    ).all()


# UPDATE ORDER
def update_order(order_id: int, request: OrderCreate, db: Session):
    try:
        order = get_order_by_id(db, order_id)

        customer = get_customer_by_id(db, request.customer_id)

        if customer.status != "Active":
            raise HTTPException(
                status_code=400,
                detail="Cannot assign order to an inactive customer"
            )

        order.order_reference = request.order_reference
        order.order_amount = request.order_amount
        order.payment_method = request.payment_method
        order.customer_id = request.customer_id
        order.status = request.status

        db.commit()
        db.refresh(order)

        loggery.info(f"Order updated: {order_id}")
        return order

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update order"
        )


   # DELETE ORDER
def delete_order(order_id: int, db: Session):
    try:
        order = get_order_by_id(db, order_id)

        db.delete(order)
        db.commit()

        loggery.info(f"Order deleted: {order_id}")

        return {
            "message": "Order deleted successfully"
        }

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to delete order"
        )


# SEARCH ORDERS BY AMOUNT RANGE
def search_orders(db: Session, min_amount: float, max_amount: float):
    if min_amount > max_amount:
        raise HTTPException(
            status_code=400,
            detail="Minimum amount cannot be greater than maximum amount"
        )

    return db.query(Order).filter(
        Order.order_amount >= min_amount,
        Order.order_amount <= max_amount
    ).all()


# FILTER ORDERS BY CUSTOMER AND STATUS

def filter_orders(db: Session, customer_id: int, status: str):
    if status not in ["Active", "Inactive"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be Active or Inactive"
        )

    return db.query(Order).filter(
        Order.customer_id == customer_id,
        Order.status == status
    ).all()


# GET TOP ORDERs
def get_top_orders(db: Session, limit: int):
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100"
        )

    return db.query(Order).order_by(
        Order.order_amount.desc(),
        Order.order_id.asc()
    ).limit(limit).all()
