from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from models import Base
import os
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# PostgreSQL connection with retry logic
def create_postgres_engine():
    POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://user:password@postgres-service:5432/products")
    max_retries = 5
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            engine = create_engine(POSTGRES_URL, pool_pre_ping=True)
            # Test connection
            with engine.connect() as conn:
                logger.info("Successfully connected to PostgreSQL")
            return engine
        except OperationalError as e:
            logger.warning(f"PostgreSQL connection failed (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                logger.error("Failed to connect to PostgreSQL after all retries")
                raise

engine = create_postgres_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# MongoDB connection with retry logic
def create_mongo_client():
    MONGO_URL = os.getenv("MONGO_URL", "mongodb://user:password@mongodb-service:27017/")
    max_retries = 5
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
            # Test connection
            client.admin.command('ismaster')
            logger.info("Successfully connected to MongoDB")
            return client
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.warning(f"MongoDB connection failed (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                logger.error("Failed to connect to MongoDB after all retries")
                raise

mongo_client = create_mongo_client()
mongo_db = mongo_client["api_logs"]
api_logs_collection = mongo_db["requests"]

def init_db():
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise

def get_db():
    db = SessionLocal()
    try:
        yield db
    except SQLAlchemyError as e:
        logger.error(f"Database error: {e}")
        db.rollback()
        raise
    finally:
        db.close()