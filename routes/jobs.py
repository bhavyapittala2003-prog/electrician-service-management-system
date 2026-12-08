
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

from datetime import date, datetime

from database import get_db
from models import Customer, ServiceJob


# =====================================
# ROUTER CONFIGURATION
# =====================================

router = APIRouter()

templates = Jinja2Templates(directory="templates")


# =====================================
# 1. DISPLAY ALL SERVICE JOBS
# =====================================

@router.get("/jobs/")
def get_jobs(
    req: Request,
    db: Session = Depends(get_db)
):

    # Get all customers for the dropdown
    customers = db.query(Customer).all()

    # Get service jobs with customer details
    jobs = db.query(
        ServiceJob,
        Customer
    ).join(
        Customer,
        ServiceJob.customer_id == Customer.id
    ).all()

    return templates.TemplateResponse(
        request=req,
        name="jobs.html",
        context={
            "customers": customers,
            "jobs": jobs
        }
    )


# =====================================
# 2. ADD NEW SERVICE JOB
# =====================================

@router.post("/jobs/")
def create_job(
    customer_id: int = Form(...),
    service_type: str = Form(...),
    description: str = Form(...),
    appointment_date: date = Form(...),
    status: str = Form("Pending"),
    db: Session = Depends(get_db)
):

    # Check whether the customer exists
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Create new service job
    new_job = ServiceJob(
        customer_id=customer_id,
        service_type=service_type,
        description=description,
        appointment_date=datetime.combine(
            appointment_date,
            datetime.min.time()
        ),
        status=status
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return RedirectResponse(
        url="/jobs/",
        status_code=303
    )


# =====================================
# 3. DISPLAY EDIT JOB PAGE
# =====================================

@router.get("/jobs/edit/{job_id}")
def edit_job_page(
    job_id: int,
    req: Request,
    db: Session = Depends(get_db)
):

    job = db.query(ServiceJob).filter(
        ServiceJob.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Service job not found"
        )

    customers = db.query(Customer).all()

    return templates.TemplateResponse(
        request=req,
        name="edit_job.html",
        context={
            "job": job,
            "customers": customers
        }
    )


# =====================================
# 4. UPDATE SERVICE JOB
# =====================================

@router.post("/jobs/edit/{job_id}")
def update_job(
    job_id: int,
    customer_id: int = Form(...),
    service_type: str = Form(...),
    description: str = Form(...),
    appointment_date: date = Form(...),
    status: str = Form(...),
    db: Session = Depends(get_db)
):

    job = db.query(ServiceJob).filter(
        ServiceJob.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Service job not found"
        )

    # Validate selected customer
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Update job details
    job.customer_id = customer_id
    job.service_type = service_type
    job.description = description

    job.appointment_date = datetime.combine(
        appointment_date,
        datetime.min.time()
    )

    job.status = status

    db.commit()

    return RedirectResponse(
        url="/jobs/",
        status_code=303
    )


# =====================================
# 5. DELETE SERVICE JOB
# =====================================

@router.post("/jobs/delete/{job_id}")
def delete_job(
    job_id: int,
    db: Session = Depends(get_db)
):

    job = db.query(ServiceJob).filter(
        ServiceJob.id == job_id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Service job not found"
        )

    db.delete(job)
    db.commit()

    return RedirectResponse(
        url="/jobs/",
        status_code=303
    )
