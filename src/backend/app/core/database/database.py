'''
    Postgres database connection
    Reference: https://pub.towardsai.net/building-production-ready-apis-with-fastapi-sqlalchemy-and-alembic-a-complete-guide-a4656b7e700c?gi=c2e187413a1e
'''

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, event, MetaData
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.engine import Engine, make_url
import sqlite3

load_dotenv()

# Get the database url (from the docker-compose environment variable)
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set")

class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    metadata = MetaData(naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    })
    pass


# determine which database is being used. Default to SQLite
IS_POSTGRES = False
IS_SQLITE = True
url = make_url(DATABASE_URL)
BACKEND = url.get_backend_name()
if BACKEND == "postgresql":
    IS_SQLITE = False
    IS_POSTGRES = True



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


# Dependency: Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# SQLite does not support foreign keys by default - we need to enable it
# source: https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#foreign-key-support
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if not isinstance(dbapi_connection, sqlite3.Connection):
        return                                   # Postgres etc.: do nothing
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()