"""Unit tests for the FastAPI backend"""
import pytest
from fastapi.testclient import TestClient
import pandas as pd
import os
import sys

# Add the backend directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.main import app
from app.services import data_service

client = TestClient(app)


class TestAPI:
    """Test cases for the API endpoints"""
    
    def test_root_endpoint(self):
        """Test the root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["message"] == "Food Delivery Analysis API"
    
    def test_health_check(self):
        """Test the health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_get_raw_data(self):
        """Test getting paginated raw data"""
        response = client.get("/api/data?page=1&per_page=5")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "total" in data
        assert "page" in data
        assert "per_page" in data
        assert "total_pages" in data
    
    def test_get_app_metrics(self):
        """Test getting app metrics"""
        response = client.get("/api/metrics")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            metric = data[0]
            required_fields = [
                "app", "avg_delivery_time", "avg_order_value", 
                "avg_rating", "avg_delivery_fee", "total_orders", "avg_discount"
            ]
            for field in required_fields:
                assert field in metric
    
    def test_get_features_comparison(self):
        """Test getting features comparison"""
        response = client.get("/api/features")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_swot_analysis_valid_app(self):
        """Test SWOT analysis for a valid app"""
        response = client.get("/api/swot/Swiggy")
        assert response.status_code == 200
        data = response.json()
        assert "app" in data
        assert "strengths" in data
        assert "weaknesses" in data
        assert "opportunities" in data
        assert "threats" in data
    
    def test_get_swot_analysis_invalid_app(self):
        """Test SWOT analysis for an invalid app"""
        response = client.get("/api/swot/InvalidApp")
        assert response.status_code == 400
    
    def test_get_time_series(self):
        """Test getting time series data"""
        response = client.get("/api/timeseries")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
    
    def test_upload_invalid_file_type(self):
        """Test uploading invalid file type"""
        files = {"file": ("test.txt", "invalid content", "text/plain")}
        response = client.post("/api/upload", files=files)
        assert response.status_code == 400
    
    def test_export_metrics(self):
        """Test exporting metrics as CSV"""
        response = client.get("/api/export/metrics")
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/csv; charset=utf-8"


if __name__ == "__main__":
    pytest.main([__file__])