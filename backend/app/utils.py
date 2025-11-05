"""Utility functions for data processing and analysis"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_sample_data(data_path: str = "./data/sample_data.csv") -> pd.DataFrame:
    """Load sample data from CSV file"""
    try:
        df = pd.read_csv(data_path)
        logger.info(f"Loaded {len(df)} records from {data_path}")
        return df
    except FileNotFoundError:
        logger.error(f"Data file not found: {data_path}")
        return pd.DataFrame()
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        return pd.DataFrame()


def load_features_metadata(data_path: str = "./data/features_metadata.csv") -> pd.DataFrame:
    """Load features metadata from CSV file"""
    try:
        df = pd.read_csv(data_path)
        logger.info(f"Loaded features metadata for {len(df)} apps")
        return df
    except FileNotFoundError:
        logger.error(f"Features metadata file not found: {data_path}")
        return pd.DataFrame()
    except Exception as e:
        logger.error(f"Error loading features metadata: {e}")
        return pd.DataFrame()


def calculate_app_metrics(df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """Calculate aggregated metrics by app"""
    if df.empty:
        return {}
    
    metrics = {}
    for app in df['app'].unique():
        app_data = df[df['app'] == app]
        metrics[app] = {
            'avg_delivery_time': float(app_data['delivery_time_min'].mean()),
            'avg_order_value': float(app_data['order_value'].mean()),
            'avg_rating': float(app_data['rating'].mean()),
            'avg_delivery_fee': float(app_data['delivery_fee'].mean()),
            'total_orders': int(len(app_data)),
            'avg_discount': float(app_data['discount'].mean())
        }
    
    logger.info(f"Calculated metrics for {len(metrics)} apps")
    return metrics


def generate_swot_analysis(app: str, metrics: Dict[str, float]) -> Dict[str, List[str]]:
    """Generate SWOT analysis based on app metrics"""
    swot = {
        'strengths': [],
        'weaknesses': [],
        'opportunities': [],
        'threats': []
    }
    
    # Define thresholds for analysis
    avg_rating = metrics.get('avg_rating', 0)
    avg_delivery_time = metrics.get('avg_delivery_time', 0)
    avg_delivery_fee = metrics.get('avg_delivery_fee', 0)
    total_orders = metrics.get('total_orders', 0)
    avg_discount = metrics.get('avg_discount', 0)
    
    # Strengths
    if avg_rating >= 4.0:
        swot['strengths'].append("High customer satisfaction ratings")
    if avg_delivery_time <= 30:
        swot['strengths'].append("Fast delivery service")
    if total_orders >= 100:
        swot['strengths'].append("High order volume and market presence")
    if avg_discount >= 50:
        swot['strengths'].append("Attractive discount offerings")
    
    # Weaknesses
    if avg_rating < 3.5:
        swot['weaknesses'].append("Below average customer satisfaction")
    if avg_delivery_time > 45:
        swot['weaknesses'].append("Slow delivery times")
    if avg_delivery_fee > 30:
        swot['weaknesses'].append("High delivery fees")
    if total_orders < 50:
        swot['weaknesses'].append("Limited market penetration")
    
    # Opportunities
    if avg_delivery_fee > 25:
        swot['opportunities'].append("Opportunity to reduce delivery fees and attract price-sensitive customers")
    if avg_delivery_time > 35:
        swot['opportunities'].append("Improve logistics for faster delivery")
    if avg_discount < 30:
        swot['opportunities'].append("Increase promotional offers to boost customer acquisition")
    
    # Threats
    if avg_rating < 4.0:
        swot['threats'].append("Risk of customers switching to higher-rated competitors")
    if avg_delivery_fee > 35:
        swot['threats'].append("Competition from lower-cost delivery services")
    if avg_delivery_time > 40:
        swot['threats'].append("Customer churn due to slow service")
    
    # Ensure each category has at least one item
    for category in swot:
        if not swot[category]:
            swot[category].append(f"No significant {category[:-1]} identified based on current metrics")
    
    return swot


def get_time_series_data(df: pd.DataFrame) -> Dict[str, Any]:
    """Generate time series data for growth metrics"""
    if df.empty:
        return {}
    
    try:
        # Convert date column to datetime
        df['date'] = pd.to_datetime(df['date'])
        
        # Group by app and month
        monthly_data = df.groupby(['app', df['date'].dt.to_period('M')]).agg({
            'order_id': 'count',
            'order_value': 'sum'
        }).reset_index()
        
        monthly_data['date'] = monthly_data['date'].astype(str)
        
        return monthly_data.to_dict('records')
    except Exception as e:
        logger.error(f"Error generating time series data: {e}")
        return {}


def validate_upload_data(df: pd.DataFrame) -> tuple[bool, List[str]]:
    """Validate uploaded data format"""
    required_columns = [
        'app', 'city', 'order_id', 'order_value', 'delivery_time_min',
        'delivery_fee', 'rating', 'discount', 'restaurant_count', 'date'
    ]
    
    errors = []
    
    # Check required columns
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        errors.append(f"Missing required columns: {', '.join(missing_cols)}")
    
    # Check data types and ranges
    if 'rating' in df.columns:
        invalid_ratings = df[(df['rating'] < 1) | (df['rating'] > 5)]
        if len(invalid_ratings) > 0:
            errors.append(f"Found {len(invalid_ratings)} rows with ratings outside 1-5 range")
    
    if 'order_value' in df.columns:
        negative_values = df[df['order_value'] < 0]
        if len(negative_values) > 0:
            errors.append(f"Found {len(negative_values)} rows with negative order values")
    
    return len(errors) == 0, errors