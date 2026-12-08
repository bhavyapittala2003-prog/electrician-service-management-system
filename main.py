
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from database import engine, Base
import models

from routes.customers import router as customer_router
from routes.jobs import router as job_router

app = FastAPI(
    title="Electrician Service Management System",
    description="Manage customers, service jobs and payments",
    version="1.0.0"
)

# Static files (CSS, images, JavaScript)
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Register routers
app.include_router(customer_router)
app.include_router(job_router)

# HOME PAGE - OPEN DASHBOARD
@app.get("/")
def home():
    return RedirectResponse(
        url="/dashboard/",
        status_code=303
    )