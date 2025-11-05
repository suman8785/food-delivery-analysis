"""Business logic services for the Food Delivery Analysis API"""
import pandas as pd
from typing import Dict, List, Any, Optional
import os
from .utils import (
    load_sample_data, 
    load_features_metadata, 
    calculate_app_metrics,
    generate_swot_analysis,
    get_time_series_data,
    validate_upload_data
)
from .models import AppMetrics, SWOTAnalysis, FeatureComparison
import logging

logger = logging.getLogger(__name__)


class DataService:
    """Service class for handling data operations"""
    
    def __init__(self, data_path: str = "./data"):
        self.data_path = data_path
        self.data = None
        self.features_metadata = None
        self.load_data()
    
    def load_data(self):
        """Load all required data files"""
        try:
            self.data = load_sample_data(os.path.join(self.data_path, "sample_data.csv"))
            self.features_metadata = load_features_metadata(
                os.path.join(self.data_path, "features_metadata.csv")
            )
            logger.info("Data service initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing data service: {e}")
    
    def get_paginated_data(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """Get paginated raw data"""
        if self.data.empty:
            return {
                "data": [],
                "total": 0,
                "page": page,
                "per_page": per_page,
                "total_pages": 0
            }
        
        total = len(self.data)
        total_pages = (total + per_page - 1) // per_page
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        
        page_data = self.data.iloc[start_idx:end_idx].to_dict('records')
        
        return {
            "data": page_data,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages
        }
    
    def get_app_metrics(self) -> List[AppMetrics]:
        """Get aggregated metrics for all apps"""
        if self.data.empty:
            return []
        
        metrics_dict = calculate_app_metrics(self.data)
        
        app_metrics = []
        for app, metrics in metrics_dict.items():
            app_metrics.append(AppMetrics(
                app=app,
                avg_delivery_time=metrics['avg_delivery_time'],
                avg_order_value=metrics['avg_order_value'],
                avg_rating=metrics['avg_rating'],
                avg_delivery_fee=metrics['avg_delivery_fee'],
                total_orders=metrics['total_orders'],
                avg_discount=metrics['avg_discount']
            ))
        
        return app_metrics
    
    def get_features_comparison(self) -> List[FeatureComparison]:
        """Get feature comparison data for all apps"""
        if self.features_metadata.empty:
            return []
        
        features_list = []
        for _, row in self.features_metadata.iterrows():
            features_dict = row.to_dict()
            app = features_dict.pop('app')
            
            features_list.append(FeatureComparison(
                app=app,
                features=features_dict
            ))
        
        return features_list
    
    def get_swot_analysis(self, app: str) -> Optional[SWOTAnalysis]:
        """Generate SWOT analysis for a specific app"""
        if self.data.empty:
            return None
        
        metrics_dict = calculate_app_metrics(self.data)
        
        if app not in metrics_dict:
            return None
        
        swot_dict = generate_swot_analysis(app, metrics_dict[app])
        
        return SWOTAnalysis(
            app=app,
            strengths=swot_dict['strengths'],
            weaknesses=swot_dict['weaknesses'],
            opportunities=swot_dict['opportunities'],
            threats=swot_dict['threats']
        )
    
    def get_time_series_data(self) -> List[Dict[str, Any]]:
        """Get time series data for growth analysis"""
        if self.data.empty:
            return []
        
        return get_time_series_data(self.data)
    
    def upload_data(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Process uploaded CSV data"""
        try:
            # Save uploaded file temporarily
            temp_path = os.path.join(self.data_path, f"temp_{filename}")
            
            with open(temp_path, 'wb') as f:
                f.write(file_content)
            
            # Load and validate the uploaded data
            new_data = pd.read_csv(temp_path)
            is_valid, errors = validate_upload_data(new_data)
            
            if not is_valid:
                os.remove(temp_path)
                return {
                    "message": f"Data validation failed: {'; '.join(errors)}",
                    "rows_processed": 0,
                    "success": False
                }
            
            # Replace current data with uploaded data
            self.data = new_data
            
            # Clean up temp file
            os.remove(temp_path)
            
            logger.info(f"Successfully uploaded and processed {len(new_data)} rows")
            
            return {
                "message": "Data uploaded successfully",
                "rows_processed": len(new_data),
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error processing uploaded data: {e}")
            return {
                "message": f"Error processing upload: {str(e)}",
                "rows_processed": 0,
                "success": False
            }
    
    def export_metrics_csv(self) -> str:
        """Export aggregated metrics as CSV string"""
        metrics = self.get_app_metrics()
        
        if not metrics:
            return ""
        
        # Convert to DataFrame
        metrics_data = []
        for metric in metrics:
            metrics_data.append(metric.dict())
        
        df = pd.DataFrame(metrics_data)
        return df.to_csv(index=False)


# Global data service instance
data_service = DataService()