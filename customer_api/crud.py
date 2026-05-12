from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
from .logger import logger

def get_orders_by_customer(db: Session, customer_number: int):
    result = db.execute(
        text("SELECT orderNumber, orderDate, status FROM orders WHERE customerNumber = :id ORDER BY orderDate"),
        {"id": customer_number}
    ).fetchall()
    return [dict(row._mapping) for row in result]

def get_payments_by_customer(db: Session, customer_number: int):
    result = db.execute(
        text("SELECT checkNumber, paymentDate, amount FROM payments WHERE customerNumber = :id ORDER BY paymentDate"),
        {"id": customer_number}
    ).fetchall()
    return [dict(row._mapping) for row in result]

def get_customer(db: Session, customer_number: int, include_details: bool = True):
    logger.info(f"Fetching customer with ID {customer_number}")
    result = db.execute(
        text("SELECT * FROM customers WHERE customerNumber = :id"),
        {"id": customer_number}
    ).fetchone()
    if not result:
        logger.warning(f"Customer {customer_number} not found")
        raise HTTPException(status_code=404, detail="Customer not found")

    customer = dict(result._mapping)
    if include_details:
        customer["orders"] = get_orders_by_customer(db, customer_number)
        customer["payments"] = get_payments_by_customer(db, customer_number)

    logger.info(f"Customer {customer_number} found")
    return customer

def get_customers(db: Session, skip: int = 0, limit: int = 10):
    logger.info(f"Fetching customers with skip={skip}, limit={limit}")
    result = db.execute(
        text("SELECT * FROM customers ORDER BY customerNumber OFFSET :skip LIMIT :limit"),
        {"skip": skip, "limit": limit}
    ).fetchall()
    return [dict(row._mapping) for row in result]


def _count_table(db: Session, table_name: str) -> int:
    try:
        logger.info(f"Starting count query for {table_name}")
        result = db.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
        count = int(result.scalar() or 0)
        logger.info(f"Completed count query for {table_name}: {count}")
        return count
    except Exception as exc:
        logger.error(f"Error counting {table_name}: {exc}")
        raise


def count_customers(db: Session) -> int:
    return _count_table(db, "customers")


def count_orders(db: Session) -> int:
    return _count_table(db, "orders")


def count_products(db: Session) -> int:
    return _count_table(db, "products")


def count_employees(db: Session) -> int:
    return _count_table(db, "employees")


def count_offices(db: Session) -> int:
    return _count_table(db, "offices")


def count_payments(db: Session) -> int:
    return _count_table(db, "payments")


def count_orderdetails(db: Session) -> int:
    return _count_table(db, "orderdetails")


def count_productlines(db: Session) -> int:
    return _count_table(db, "productlines")


def create_customer(db: Session, customer_data):
    logger.info("Creating new customer")
    data = customer_data.dict(exclude_unset=True)
    if data.get("customerNumber") is None:
        next_id = db.execute(
            text("SELECT COALESCE(MAX(customerNumber), 0) + 1 FROM customers")
        ).scalar()
        data["customerNumber"] = next_id

    result = db.execute(
        text("""
            INSERT INTO customers (customerNumber, customerName, contactLastName, contactFirstName, phone,
                                   addressLine1, addressLine2, city, state, postalCode, country,
                                   salesRepEmployeeNumber, creditLimit)
            VALUES (:customerNumber, :name, :last, :first, :phone, :addr1, :addr2, :city, :state, :zip, :country,
                    :salesrep, :credit)
            RETURNING customerNumber
        """),
        {
            "customerNumber": data["customerNumber"],
            "name": data["customerName"],
            "last": data["contactLastName"],
            "first": data["contactFirstName"],
            "phone": data["phone"],
            "addr1": data["addressLine1"],
            "addr2": data.get("addressLine2"),
            "city": data["city"],
            "state": data.get("state"),
            "zip": data.get("postalCode"),
            "country": data["country"],
            "salesrep": data.get("salesRepEmployeeNumber"),
            "credit": data.get("creditLimit"),
        }
    )
    db.commit()
    new_id = result.fetchone()[0]
    logger.info(f"Created customer with ID {new_id}")
    return get_customer(db, new_id)

def update_customer(db: Session, customer_number: int, customer_data):
    logger.info(f"Updating customer {customer_number}")
    updates = customer_data.dict(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")

    set_clause = ", ".join([f"{k} = :{k}" for k in updates.keys()])
    updates["id"] = customer_number
    db.execute(
        text(f"UPDATE customers SET {set_clause} WHERE customerNumber = :id"),
        updates
    )
    db.commit()
    logger.info(f"Customer {customer_number} updated")
    return get_customer(db, customer_number)

def delete_customer(db: Session, customer_number: int):
    logger.info(f"Deleting customer {customer_number}")
    db.execute(
        text("DELETE FROM customers WHERE customerNumber = :id"),
        {"id": customer_number}
    )
    db.commit()
    logger.info(f"Customer {customer_number} deleted")
    return {"message": "Customer deleted"}
