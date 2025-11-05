"""FastAPI backend for Food Delivery Analysis"""
from fastapi import FastAPI, HTTPException, File, UploadFile, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from typing import List, Optional
import logging
import os
from io import StringIO

from .models import (
    AppMetrics,
    SWOTAnalysis,
    FeatureComparison,
    DataUploadResponse,
    PaginatedResponse
)
from .services import data_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Food Delivery Analysis API",
    description="API for competitive analysis of food delivery apps in India",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Food Delivery Analysis API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "food-delivery-analysis-api"
    }


@app.get("/api/data")
async def get_raw_data(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page")
):
    """Get paginated raw data"""
    try:
        result = data_service.get_paginated_data(page, per_page)
        return result
    except Exception as e:
        logger.error(f"Error fetching raw data: {e}")
        raise HTTPException(status_code=500, detail="Error fetching data")


@app.get("/api/metrics", response_model=List[AppMetrics])
async def get_app_metrics():
    """Get aggregated metrics by app"""
    try:
        metrics = data_service.get_app_metrics()
        if not metrics:
            raise HTTPException(status_code=404, detail="No metrics data available")
        return metrics
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating metrics: {e}")
        raise HTTPException(status_code=500, detail="Error calculating metrics")


@app.get("/api/features", response_model=List[FeatureComparison])
async def get_features_comparison():
    """Get feature comparison data for all apps"""
    try:
        features = data_service.get_features_comparison()
        if not features:
            raise HTTPException(status_code=404, detail="No feature comparison data available")
        return features
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching features: {e}")
        raise HTTPException(status_code=500, detail="Error fetching feature comparison")


@app.get("/api/swot/{app}", response_model=SWOTAnalysis)
async def get_swot_analysis(app: str):
    """Get SWOT analysis for a specific app"""
    try:
        valid_apps = ["Swiggy", "Zomato", "Uber Eats"]
        if app not in valid_apps:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid app name. Must be one of: {', '.join(valid_apps)}"
            )

        swot = data_service.get_swot_analysis(app)
        if not swot:
            raise HTTPException(status_code=404, detail=f"No SWOT analysis available for {app}")

        return swot
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating SWOT analysis: {e}")
        raise HTTPException(status_code=500, detail="Error generating SWOT analysis")


@app.get("/api/timeseries")
async def get_time_series():
    """Get time series data for growth analysis"""
    try:
        timeseries_data = data_service.get_time_series_data()
        return {"data": timeseries_data}
    except Exception as e:
        logger.error(f"Error fetching time series data: {e}")
        raise HTTPException(status_code=500, detail="Error fetching time series data")


@app.post("/api/upload", response_model=DataUploadResponse)
async def upload_data(file: UploadFile = File(...)):
    """Upload CSV data to replace/augment dataset"""
    try:
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="File must be a CSV")

        content = await file.read()

        result = data_service.upload_data(content, file.filename)
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["message"])

        return DataUploadResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing file upload: {e}")
        raise HTTPException(status_code=500, detail="Error processing file upload")


@app.get("/api/export/metrics")
async def export_metrics():
    """Export aggregated metrics as CSV"""
    try:
        csv_content = data_service.export_metrics_csv()
        if not csv_content:
            raise HTTPException(status_code=404, detail="No metrics data to export")

        def iter_csv():
            yield csv_content

        return StreamingResponse(
            iter_csv(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=app_metrics.csv"}
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting metrics: {e}")
        raise HTTPException(status_code=500, detail="Error exporting metrics")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=int(os.getenv("BACKEND_PORT", 8000)),
        reload=True
    )
