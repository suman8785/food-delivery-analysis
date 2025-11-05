"""Data models for the Food Delivery Analysis API"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class OrderRecord(BaseModel):
    """Individual order record from food delivery apps"""
    app: str = Field(..., description="App name (Swiggy, Zomato, Uber Eats)")
    city: str = Field(..., description="City where order was placed")
    order_id: str = Field(..., description="Unique order identifier")
    order_value: float = Field(..., description="Order value in INR")
    delivery_time_min: int = Field(..., description="Delivery time in minutes")
    delivery_fee: float = Field(..., description="Delivery fee in INR")
    rating: float = Field(..., description="Customer rating (1-5)")
    discount: float = Field(..., description="Discount amount in INR")
    restaurant_count: int = Field(..., description="Number of restaurants in area")
    date: str = Field(..., description="Order date (YYYY-MM-DD)")


class AppMetrics(BaseModel):
    """Aggregated metrics for a food delivery app"""
    app: str
    avg_delivery_time: float
    avg_order_value: float
    avg_rating: float
    avg_delivery_fee: float
    total_orders: int
    avg_discount: float


class FeatureComparison(BaseModel):
    """Feature comparison data for apps"""
    app: str
    features: Dict[str, Any]


class SWOTAnalysis(BaseModel):
    """SWOT Analysis for an app"""
    app: str
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]


class DataUploadResponse(BaseModel):
    """Response for data upload endpoint"""
    message: str
    rows_processed: int
    success: bool


class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    data: List[Dict[str, Any]]
    total: int
    page: int
    per_page: int
    total_pages: int