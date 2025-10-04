from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from models import ProductDB, ProductCreate, ProductResponse
from database import get_db, init_db, api_logs_collection, engine
from datetime import datetime
import prometheus_client as prom
from prometheus_client import Counter, Histogram
import time
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Product Management API")

# Prometheus metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP Requests', ['method', 'endpoint', 'status_code'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP request latency', ['endpoint'])

@app.on_event("startup")
async def startup_event():
    logger.info("Starting FastAPI application...")
    try:
        # Initialize database with retry logic
        max_retries = 5
        for attempt in range(max_retries):
            try:
                init_db()
                logger.info("Database initialized successfully")
                break
            except Exception as e:
                logger.warning(f"Database initialization failed (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)
                else:
                    logger.error("Database initialization failed after all retries")
                    raise
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

@app.middleware("http")
async def log_requests(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # Log to MongoDB
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "method": request.method,
        "endpoint": request.url.path,
        "status_code": response.status_code,
        "process_time": process_time,
        "client_host": request.client.host if request.client else None
    }
    
    # Try to capture request body for POST requests
    if request.method == "POST":
        try:
            body = await request.body()
            if body:
                log_entry["request_body"] = body.decode()[:1000]  # Limit size
        except:
            log_entry["request_body"] = "Unable to read"
    
    try:
        api_logs_collection.insert_one(log_entry)
    except Exception as e:
        logger.error(f"Failed to log to MongoDB: {e}")
    
    # Update Prometheus metrics
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path, status_code=response.status_code).inc()
    REQUEST_LATENCY.labels(endpoint=request.url.path).observe(process_time)
    
    return response

@app.post("/products/", response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    with REQUEST_LATENCY.labels(endpoint="/products/").time():
        db_product = ProductDB(
            name=product.name,
            description=product.description,
            price=product.price,
            expiry_date=product.expiry_date
        )
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product

@app.get("/products/", response_model=list[ProductResponse])
def list_products(db: Session = Depends(get_db)):
    with REQUEST_LATENCY.labels(endpoint="/products/").time():
        products = db.query(ProductDB).all()
        return products

@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    with REQUEST_LATENCY.labels(endpoint="/products/{product_id}").time():
        product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        db.delete(product)
        db.commit()
        return {"message": "Product deleted successfully"}

@app.get("/metrics")
def metrics():
    return prom.generate_latest()

@app.get("/health")
def health_check():
    try:
        # Test database connection with proper SQLAlchemy syntax
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}, 503

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")