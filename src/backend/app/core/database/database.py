'''
    Postgres database connection
    Reference: https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
'''

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()
DATABASE_URL = os.getenv("PG_DATABASE_URL")

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass

# Create database engine (manages connection pool)
engine = create_engine(
    DATABASE_URL,
    echo=False,         # Set True to see SQL queries
    future=True,        # Use SQLAlchemy 2.0 style
    pool_size=5,        # Maintains 5 persistent connections
    max_overflow=10,    # Can create 10 additional temporary connections
    pool_timeout=30,    # Wait 30 seconds for available connection
    pool_recycle=3600,  # Recycle connections after 1 hour
    pool_pre_ping=True  # Test connection before using
)

# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    future=True
)