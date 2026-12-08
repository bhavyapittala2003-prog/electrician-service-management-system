
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


# =====================================
# DATABASE CONFIGURATION
# =====================================

DATABASE_URL = "sqlite:///./electrician.db"


# =====================================
# CREATE DATABASE ENGINE
# =====================================

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False
    }
)


# =====================================
# CREATE DATABASE SESSION
# =====================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# =====================================
# DECLARATIVE BASE
# =====================================

Base = declarative_base()


# =====================================
# DATABASE SESSION DEPENDENCY
# =====================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
