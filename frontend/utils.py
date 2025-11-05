"""Utility functions for the Streamlit frontend"""
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from typing import Dict, List, Any, Optional
import os


class APIClient:
    """Client for communicating with the backend API"""
    
    def __init__(self, base_url: str = None):
        self.base_url = base_url or os.getenv("API_BASE_URL", "http://localhost:8000")
    
    def get_data(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """Get paginated raw data"""
        try:
            response = requests.get(
                f"{self.base_url}/api/data",
                params={"page": page, "per_page": per_page}
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Error fetching data: {e}")
            return {"data": [], "total": 0, "page": 1, "per_page": per_page, "total_pages": 0}
    
    def get_metrics(self) -> List[Dict[str, Any]]:
        """Get app metrics"""
        try:
            response = requests.get(f"{self.base_url}/api/metrics")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Error fetching metrics: {e}")
            return []
    
    def get_features(self) -> List[Dict[str, Any]]:
        """Get feature comparison data"""
        try:
            response = requests.get(f"{self.base_url}/api/features")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Error fetching features: {e}")
            return []
    
    def get_swot(self, app: str) -> Dict[str, Any]:
        """Get SWOT analysis for an app"""
        try:
            response = requests.get(f"{self.base_url}/api/swot/{app}")
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Error fetching SWOT analysis: {e}")
            return {}
    
    def get_timeseries(self) -> List[Dict[str, Any]]:
        """Get time series data"""
        try:
            response = requests.get(f"{self.base_url}/api/timeseries")
            response.raise_for_status()
            return response.json().get("data", [])
        except Exception as e:
            st.error(f"Error fetching time series data: {e}")
            return []
    
    def upload_file(self, file) -> Dict[str, Any]:
        """Upload CSV file"""
        try:
            files = {"file": (file.name, file, "text/csv")}
            response = requests.post(f"{self.base_url}/api/upload", files=files)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Error uploading file: {e}")
            return {"success": False, "message": str(e)}
    
    def export_metrics(self) -> Optional[str]:
        """Export metrics as CSV"""
        try:
            response = requests.get(f"{self.base_url}/api/export/metrics")
            response.raise_for_status()
            return response.text
        except Exception as e:
            st.error(f"Error exporting metrics: {e}")
            return None


def create_metrics_comparison_chart(metrics: List[Dict[str, Any]]) -> go.Figure:
    """Create a comparison chart for key metrics"""
    if not metrics:
        return go.Figure()
    
    apps = [m['app'] for m in metrics]
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Average Delivery Time', 'Average Order Value', 
                       'Average Rating', 'Average Delivery Fee'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Delivery Time
    fig.add_trace(
        go.Bar(x=apps, y=[m['avg_delivery_time'] for m in metrics], name='Delivery Time'),
        row=1, col=1
    )
    
    # Order Value
    fig.add_trace(
        go.Bar(x=apps, y=[m['avg_order_value'] for m in metrics], name='Order Value'),
        row=1, col=2
    )
    
    # Rating
    fig.add_trace(
        go.Bar(x=apps, y=[m['avg_rating'] for m in metrics], name='Rating'),
        row=2, col=1
    )
    
    # Delivery Fee
    fig.add_trace(
        go.Bar(x=apps, y=[m['avg_delivery_fee'] for m in metrics], name='Delivery Fee'),
        row=2, col=2
    )
    
    fig.update_layout(height=600, showlegend=False, title_text="Key Metrics Comparison")
    return fig


def create_radar_chart(metrics: List[Dict[str, Any]]) -> go.Figure:
    """Create radar chart for UX comparison"""
    if not metrics:
        return go.Figure()
    
    # Normalize metrics to 0-5 scale for radar chart
    categories = ['Delivery Speed', 'Value for Money', 'Rating', 'Affordability']
    
    fig = go.Figure()
    
    for metric in metrics:
        # Normalize values (invert delivery time and fee since lower is better)
        delivery_speed = 5 - (metric['avg_delivery_time'] / 60 * 5)  # Normalize to 0-5
        value_for_money = metric['avg_order_value'] / 500 * 5  # Normalize to 0-5
        rating = metric['avg_rating']
        affordability = 5 - (metric['avg_delivery_fee'] / 50 * 5)  # Normalize to 0-5
        
        values = [max(0, min(5, v)) for v in [delivery_speed, value_for_money, rating, affordability]]
        
        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],  # Close the polygon
            theta=categories + [categories[0]],
            fill='toself',
            name=metric['app']
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 5]
            )),
        showlegend=True,
        title="App Performance Radar Chart"
    )
    
    return fig


def create_time_series_chart(timeseries_data: List[Dict[str, Any]]) -> go.Figure:
    """Create time series chart for growth analysis"""
    if not timeseries_data:
        return go.Figure()
    
    df = pd.DataFrame(timeseries_data)
    
    fig = px.line(
        df, 
        x='date', 
        y='order_id', 
        color='app',
        title='Order Volume Growth Over Time',
        labels={'order_id': 'Number of Orders', 'date': 'Month'}
    )
    
    fig.update_layout(height=400)
    return fig


def generate_recommendations(metrics: List[Dict[str, Any]]) -> str:
    """Generate AI-like recommendations based on metrics"""
    if not metrics:
        return "No data available for recommendations."
    
    recommendations = []
    
    # Find best and worst performers
    best_rating = max(metrics, key=lambda x: x['avg_rating'])
    fastest_delivery = min(metrics, key=lambda x: x['avg_delivery_time'])
    most_orders = max(metrics, key=lambda x: x['total_orders'])
    lowest_fee = min(metrics, key=lambda x: x['avg_delivery_fee'])
    
    recommendations.append(f"**Market Leader Analysis:**")
    recommendations.append(f"• {best_rating['app']} leads in customer satisfaction with {best_rating['avg_rating']:.1f} rating")
    recommendations.append(f"• {fastest_delivery['app']} has the fastest delivery at {fastest_delivery['avg_delivery_time']:.1f} minutes")
    recommendations.append(f"• {most_orders['app']} dominates market share with {most_orders['total_orders']} orders")
    recommendations.append(f"• {lowest_fee['app']} offers most competitive delivery fees at ₹{lowest_fee['avg_delivery_fee']:.1f}")
    
    recommendations.append(f"\n**Strategic Recommendations:**")
    
    for metric in metrics:
        app = metric['app']
        issues = []
        opportunities = []
        
        if metric['avg_delivery_time'] > 35:
            issues.append("slow delivery times")
            opportunities.append("optimize logistics network")
        
        if metric['avg_rating'] < 4.0:
            issues.append("customer satisfaction")
            opportunities.append("improve service quality")
        
        if metric['avg_delivery_fee'] > 30:
            issues.append("high delivery fees")
            opportunities.append("review pricing strategy")
        
        if issues:
            recommendations.append(f"• **{app}**: Focus on {', '.join(issues)}. Consider: {', '.join(opportunities)}")
        else:
            recommendations.append(f"• **{app}**: Strong performance across key metrics. Focus on market expansion.")
    
    return "\n".join(recommendations)