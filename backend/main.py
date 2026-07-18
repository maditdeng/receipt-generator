import uvicorn
import logging
from fastapi import FastAPI, status
from app.config import settings
from app.routes import receipt

# Configure logging format conforming to professional standards
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="Production-grade, secure, asynchronous backend microservice for AI Automated Receipt Generation",
    version="1.0.0"
)

# Register routers
app.include_router(receipt.router, prefix=settings.API_V1_STR)

@app.get("/health", status_code=status.HTTP_200_OK, tags=["Health"])
async def health_check():
    """
    Service health check endpoint.
    """
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": "1.0.0"
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
