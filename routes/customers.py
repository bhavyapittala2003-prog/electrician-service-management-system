
from fastapi import (
    APIRouter,
    Depends,
    Request,
    Form,
    HTTPException
)
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from database import get_db
from models import Customer, ServiceJob, Payment

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# =====================================================
# CUSTOMER MANAGEMENT
# =====================================================

@router.get("/customers/")
def get_all_customers(
    req: Request,
    search: str = "",
    db: Session = Depends(get_db)
):
    query = db.query(Customer)

    if search:
        query = query.filter(
            (Customer.name.contains(search)) |
            (Customer.phone.contains(search))
        )

    customers = query.all()

    return templates.TemplateResponse(
        request=req,
        name="Home.html",
        context={
            "customers": customers,
            "search": search
        }
    )

@router.post("/customers/")
def create_customer(
    name: str = Form(...),
    phone: str = Form(...),
    address: str = Form(...),
    db: Session = Depends(get_db)
):
    new_customer = Customer(
        name=name,
        phone=phone,
        address=address
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return RedirectResponse(
        url="/customers/",
        status_code=303
    )

@router.get("/customers/edit/{customer_id}")
def edit_customer_page(
    customer_id: int,
    req: Request,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return templates.TemplateResponse(
        request=req,
        name="edit_customer.html",
        context={"customer": customer}
    )

@router.post("/customers/edit/{customer_id}")
def update_customer(
    customer_id: int,
    name: str = Form(...),
    phone: str = Form(...),
    address: str = Form(...),
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    customer.name = name
    customer.phone = phone
    customer.address = address

    db.commit()

    return RedirectResponse(
        url="/customers/",
        status_code=303
    )

@router.post("/customers/delete/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Do not delete customers who have service history.
    existing_job = db.query(ServiceJob).filter(
        ServiceJob.customer_id == customer_id
    ).first()

    if existing_job:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete customer with existing service jobs."
        )

    db.delete(customer)
    db.commit()

    return RedirectResponse(
        url="/customers/",
        status_code=303
    )

# =====================================================
# PAYMENT MANAGEMENT
# =====================================================

@router.get("/payments/")
def get_all_payments(
    req: Request,
    db: Session = Depends(get_db)
):
    # Get payments with their related service jobs and customers.
    payments = (
        db.query(Payment, ServiceJob, Customer)
        .join(
            ServiceJob,
            Payment.job_id == ServiceJob.id
        )
        .join(
            Customer,
            ServiceJob.customer_id == Customer.id
        )
        .order_by(Payment.payment_date.desc())
        .all()
    )

    # Jobs available for recording a payment.
    jobs = (
        db.query(ServiceJob, Customer)
        .join(
            Customer,
            ServiceJob.customer_id == Customer.id
        )
        .order_by(ServiceJob.id.desc())
        .all()
    )

    total_revenue = (
        db.query(func.coalesce(func.sum(Payment.amount), 0))
        .scalar()
    )

    return templates.TemplateResponse(
        request=req,
        name="payments.html",
        context={
            "payments": payments,
            "jobs": jobs,
            "total_revenue": total_revenue
        }
    )

@router.post("/payments/")
def create_payment(
    job_id: int = Form(...),
    amount: Decimal = Form(...),
    payment_method: str = Form(...),
    payment_date: Optional[date] = Form(None),
    db: Session = Depends(get_db)
):
    # Validate payment amount.
    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Payment amount must be greater than zero."
        )

    # Check whether the service job exists.
    job = db.query(ServiceJob).filter(
        ServiceJob.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Service job not found"
        )

    new_payment = Payment(
        job_id=job_id,
        amount=amount,
        payment_method=payment_method
    )

    if payment_date:
        new_payment.payment_date = datetime.combine(
            payment_date,
            datetime.min.time()
        )

    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)

    return RedirectResponse(
        url="/payments/",
        status_code=303
    )

@router.get("/payments/edit/{payment_id}")
def edit_payment_page(
    payment_id: int,
    req: Request,
    db: Session = Depends(get_db)
):
    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    jobs = (
        db.query(ServiceJob, Customer)
        .join(
            Customer,
            ServiceJob.customer_id == Customer.id
        )
        .all()
    )

    return templates.TemplateResponse(
        request=req,
        name="edit_payment.html",
        context={
            "payment": payment,
            "jobs": jobs
        }
    )

@router.post("/payments/edit/{payment_id}")
def update_payment(
    payment_id: int,
    job_id: int = Form(...),
    amount: Decimal = Form(...),
    payment_method: str = Form(...),
    payment_date: Optional[date] = Form(None),
    db: Session = Depends(get_db)
):
    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Payment amount must be greater than zero."
        )

    job = db.query(ServiceJob).filter(
        ServiceJob.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Service job not found"
        )

    payment.job_id = job_id
    payment.amount = amount
    payment.payment_method = payment_method

    if payment_date:
        payment.payment_date = datetime.combine(
            payment_date,
            datetime.min.time()
        )

    db.commit()

    return RedirectResponse(
        url="/payments/",
        status_code=303
    )

@router.post("/payments/delete/{payment_id}")
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db)
):
    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    db.delete(payment)
    db.commit()

    return RedirectResponse(
        url="/payments/",
        status_code=303
    )

# =====================================================
# DASHBOARD
# =====================================================

@router.get("/dashboard/")
def dashboard(
    req: Request,
    db: Session = Depends(get_db)
):

    # Total customers
    total_customers = db.query(
        func.count(Customer.id)
    ).scalar() or 0

    # Total service jobs
    total_jobs = db.query(
        func.count(ServiceJob.id)
    ).scalar() or 0

    # Pending jobs
    pending_jobs = db.query(
        func.count(ServiceJob.id)
    ).filter(
        ServiceJob.status == "Pending"
    ).scalar() or 0

    # In-progress jobs
    in_progress_jobs = db.query(
        func.count(ServiceJob.id)
    ).filter(
        ServiceJob.status == "In Progress"
    ).scalar() or 0

    # Completed jobs
    completed_jobs = db.query(
        func.count(ServiceJob.id)
    ).filter(
        ServiceJob.status == "Completed"
    ).scalar() or 0

    # Total revenue from all recorded payments
    total_revenue = db.query(
        func.coalesce(func.sum(Payment.amount), 0)
    ).scalar() or 0

    # Total number of payment transactions
    total_payments = db.query(
        func.count(Payment.id)
    ).scalar() or 0

    # Latest service jobs
    recent_jobs = (
        db.query(ServiceJob, Customer)
        .join(
            Customer,
            ServiceJob.customer_id == Customer.id
        )
        .order_by(
            ServiceJob.id.desc()
        )
        .limit(5)
        .all()
    )

    # Latest payment transactions
    recent_payments = (
        db.query(Payment, ServiceJob, Customer)
        .join(
            ServiceJob,
            Payment.job_id == ServiceJob.id
        )
        .join(
            Customer,
            ServiceJob.customer_id == Customer.id
        )
        .order_by(
            Payment.payment_date.desc()
        )
        .limit(5)
        .all()
    )

    return templates.TemplateResponse(
        request=req,
        name="dashboard.html",
        context={
            "total_customers": total_customers,
            "total_jobs": total_jobs,
            "pending_jobs": pending_jobs,
            "in_progress_jobs": in_progress_jobs,
            "completed_jobs": completed_jobs,
            "total_revenue": total_revenue,
            "total_payments": total_payments,
            "recent_jobs": recent_jobs,
            "recent_payments": recent_payments
        }
    )