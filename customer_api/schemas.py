from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class CustomerCreate(BaseModel):
    customerNumber: Optional[int] = None
    customerName: str
    contactLastName: str
    contactFirstName: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str] = None
    city: str
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: str
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[float] = None

class CustomerUpdate(BaseModel):
    customerName: Optional[str] = None
    contactLastName: Optional[str] = None
    contactFirstName: Optional[str] = None
    phone: Optional[str] = None
    addressLine1: Optional[str] = None
    addressLine2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: Optional[str] = None
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[float] = None

class OrderItem(BaseModel):
    orderNumber: int
    orderDate: datetime
    status: str

class PaymentItem(BaseModel):
    checkNumber: str
    paymentDate: datetime
    amount: float

class CustomerOut(BaseModel):
    customerNumber: int
    customerName: str
    contactLastName: str
    contactFirstName: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str] = None
    city: str
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: str
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[float] = None
    orders: List[OrderItem] = Field(default_factory=list)
    payments: List[PaymentItem] = Field(default_factory=list)

    class Config:
        from_attributes = True
