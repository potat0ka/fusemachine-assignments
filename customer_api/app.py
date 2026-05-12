from fastapi import FastAPI
from .routers import router, counts_router
from .logger import logger

app = FastAPI(title="Customer API")
app.include_router(counts_router)
app.include_router(router)

@app.get("/")
def welcome():
    return {
        "message": "Welcome to the Customer API.",
        "endpoints": {
            "customers_count": "/customers/count",
            "overall_counts": "/overall_counts",
            "api_docs": "/docs"
        },
        "note": "This service supports customer count, overall table counts, and API documentation."
    }

@app.on_event("startup")
def startup():
    logger.info("API started")

@app.on_event("shutdown")
def shutdown():
    logger.info("API shutting down")