from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List
import asyncio
import time

from ..database import get_db, SessionLocal
from ..schemas import CustomerCreate, CustomerUpdate, CustomerOut
from ..crud import (
    get_customer,
    get_customers,
    create_customer,
    update_customer,
    delete_customer,
    count_customers,
    count_orders,
    count_products,
    count_employees,
    count_offices,
    count_payments,
    count_orderdetails,
    count_productlines,
)
from ..logger import logger

router = APIRouter(prefix="/customers", tags=["Customers"])
counts_router = APIRouter(tags=["Counts"])


def _run_count_with_new_session(count_fn):
    db = SessionLocal()
    try:
        return count_fn(db)
    finally:
        db.close()


def _build_count_response(name: str, count: int) -> dict:
    return {name: count}


@router.get("/", response_model=List[CustomerOut])
def list_customers(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    logger.info(f"GET /customers?skip={skip}&limit={limit}")
    return get_customers(db, skip, limit)

@router.get("/{customerNumber}", response_model=CustomerOut)
def read_customer(customerNumber: int, db: Session = Depends(get_db)):
    logger.info(f"GET /customers/{customerNumber}")
    return get_customer(db, customerNumber)

@router.post("/", response_model=CustomerOut, status_code=201)
def add_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    logger.info("POST /customers")
    return create_customer(db, customer)

@router.put("/{customerNumber}", response_model=CustomerOut)
def modify_customer(customerNumber: int, customer: CustomerUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT /customers/{customerNumber}")
    return update_customer(db, customerNumber, customer)

@router.delete("/{customerNumber}", status_code=204)
def remove_customer(customerNumber: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE /customers/{customerNumber}")
    delete_customer(db, customerNumber)
    return None


@counts_router.get("/customers/count")
def customers_count(db: Session = Depends(get_db)):
    logger.info("GET /customers/count")
    count = count_customers(db)
    logger.info(f"/customers/count responded with {count}")
    return {"customers": count}


@counts_router.get("/orders/count")
def orders_count(db: Session = Depends(get_db)):
    logger.info("GET /orders/count")
    count = count_orders(db)
    logger.info(f"/orders/count responded with {count}")
    return {"orders": count}


@counts_router.get("/products/count")
def products_count(db: Session = Depends(get_db)):
    logger.info("GET /products/count")
    count = count_products(db)
    logger.info(f"/products/count responded with {count}")
    return {"products": count}


@counts_router.get("/employees/count")
def employees_count(db: Session = Depends(get_db)):
    logger.info("GET /employees/count")
    count = count_employees(db)
    logger.info(f"/employees/count responded with {count}")
    return {"employees": count}


@counts_router.get("/offices/count")
def offices_count(db: Session = Depends(get_db)):
    logger.info("GET /offices/count")
    count = count_offices(db)
    logger.info(f"/offices/count responded with {count}")
    return {"offices": count}


@counts_router.get("/payments/count")
def payments_count(db: Session = Depends(get_db)):
    logger.info("GET /payments/count")
    count = count_payments(db)
    logger.info(f"/payments/count responded with {count}")
    return {"payments": count}


@counts_router.get("/orderdetails/count")
def orderdetails_count(db: Session = Depends(get_db)):
    logger.info("GET /orderdetails/count")
    count = count_orderdetails(db)
    logger.info(f"/orderdetails/count responded with {count}")
    return {"orderdetails": count}


@counts_router.get("/productlines/count")
def productlines_count(db: Session = Depends(get_db)):
    logger.info("GET /productlines/count")
    count = count_productlines(db)
    logger.info(f"/productlines/count responded with {count}")
    return {"productlines": count}


@counts_router.get("/overall_counts")
async def overall_counts():
    logger.info("GET /overall_counts called")
    start_time = time.perf_counter()

    count_functions = {
        "customers": count_customers,
        "orders": count_orders,
        "products": count_products,
        "employees": count_employees,
        "offices": count_offices,
        "payments": count_payments,
        "orderdetails": count_orderdetails,
        "productlines": count_productlines,
    }

    logger.info("Starting all count queries concurrently")
    tasks = [asyncio.to_thread(_run_count_with_new_session, fn) for fn in count_functions.values()]
    results = await asyncio.gather(*tasks)
    total_time = time.perf_counter() - start_time

    logger.info(f"Async gather complete in {total_time:.3f}s")
    response = {name: count for name, count in zip(count_functions.keys(), results)}
    logger.info(f"/overall_counts response: {response}")
    return response