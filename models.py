
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Numeric,
    DateTime,
    func
)

from database import Base


# =====================================
# CUSTOMER MODEL
# =====================================

class Customer(Base):

    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    phone = Column(String(15), nullable=False)

    address = Column(String(255), nullable=False)


# =====================================
# SERVICE JOB MODEL
# =====================================

class ServiceJob(Base):

    __tablename__ = "service_jobs"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    service_type = Column(String(100), nullable=False)

    description = Column(String(500), nullable=False)

    appointment_date = Column(DateTime, nullable=False)

    status = Column(
        String(30),
        nullable=False,
        default="Pending"
    )


# =====================================
# PAYMENT MODEL
# =====================================

class Payment(Base):

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    job_id = Column(
        Integer,
        ForeignKey("service_jobs.id"),
        nullable=False
    )

    amount = Column(
        Numeric(10, 2),
        nullable=False
    )

    payment_method = Column(
        String(50),
        nullable=False
    )

    payment_date = Column(
        DateTime,
        nullable=False,
        default=func.now()
    )
