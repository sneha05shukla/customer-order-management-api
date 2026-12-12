
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from models.customer_model import Customer
from schemas.customer_schema import CustomerCreate


def create_customer(request: CustomerCreate, db: Session):
    try:
        existing_customer = db.query(Customer).filter(
            Customer.customer_name == request.customer_name
        ).first()

        if existing_customer:
            raise HTTPException(
                status_code=409,
                detail="Customer name already exists",
            )

        customer = Customer(
            customer_name=request.customer_name,
            description=request.description,
            status=request.status,
        )

        db.add(customer)
        db.commit()
        db.refresh(customer)

        return customer

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Customer name already exists",
        )

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating customer",
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create customer",
        )


def get_customer_by_id(db: Session, customer_id: int):
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer

# GET ALL CUSTOMERS
def get_all_customers(db: Session):
    return db.query(Customer).all()


# UPDATE CUSTOMER
def update_customer(customer_id: int, request: CustomerCreate, db: Session):
    try:
        customer = get_customer_by_id(db, customer_id)

        existing_customer = db.query(Customer).filter(
            Customer.customer_name == request.customer_name,
            Customer.customer_id != customer_id
        ).first()

        if existing_customer:
            raise HTTPException(
                status_code=409,
                detail="Customer name already exists"
            )

        customer.customer_name = request.customer_name
        customer.description = request.description
        customer.status = request.status

        db.commit()
        db.refresh(customer)

        return customer

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update customer"
        )


# DELETE CUSTOMER
def delete_customer(customer_id: int, db: Session):
    try:
        customer = get_customer_by_id(db, customer_id)

        if customer.orders:
            raise HTTPException(
                status_code=409,
                detail="Cannot delete customer because orders exist"
            )

        db.delete(customer)
        db.commit()

        return {
            "message": "Customer deleted successfully"
        }

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to delete customer"
        )


# CUSTOMER ORDER SUMMARY
def get_customer_summary(customer_id: int, db: Session):
    from sqlalchemy import func
    from models.order_model import Order

    customer = get_customer_by_id(db, customer_id)

    result = db.query(
        func.count(Order.order_id),
        func.coalesce(func.sum(Order.order_amount), 0),
        func.avg(Order.order_amount),
        func.min(Order.order_amount),
        func.max(Order.order_amount)
    ).filter(
        Order.customer_id == customer_id
    ).first()

    return {
        "customer_id": customer.customer_id,
        "count": result[0],
        "total": result[1],
        "average": result[2],
        "minimum": result[3],
        "maximum": result[4]
    }
