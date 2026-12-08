
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal


# =====================================
# CUSTOMER SCHEMAS
# =====================================

class CustomerCreate(BaseModel):

    name: str = Field(..., min_length=2, max_length=100)

    phone: str = Field(..., min_length=10, max_length=15)

    address: str = Field(..., min_length=3, max_length=255)


class CustomerResponse(BaseModel):

    id: int
    name: str
    phone: str
    address: str

    class Config:
        from_attributes = True


# =====================================
# SERVICE JOB SCHEMAS
# =====================================

class ServiceJobCreate(BaseModel):

    customer_id: int

    service_type: str = Field(..., min_length=2, max_length=100)

    description: str = Field(..., min_length=3, max_length=500)

    appointment_date: datetime

    status: str = "Pending"


class ServiceJobResponse(BaseModel):

    id: int
    customer_id: int
    service_type: str
    description: str
    appointment_date: datetime
    status: str

    class Config:
        from_attributes = True


# =====================================
# PAYMENT SCHEMAS
# =====================================

class PaymentCreate(BaseModel):

    job_id: int

    amount: Decimal = Field(..., gt=0)

    payment_method: str = Field(..., min_length=2, max_length=50)


class PaymentResponse(BaseModel):

    id: int
    job_id: int
    amount: Decimal
    payment_method: str
    payment_date: datetime

    class Config:
        from_attributes = True
