# Food Delivery Apps Competitive Analysis

A comprehensive analysis platform for comparing food delivery applications (Swiggy, Zomato, Uber Eats) in the Indian market using FastAPI backend and Streamlit frontend.

## 🎯 Project Overview

This project provides an interactive dashboard to analyze and compare the performance of major food delivery platforms in India. It includes metrics analysis, feature comparison, SWOT analysis, and growth trends visualization.

## 🏗️ Architecture
┌─────────────────┐ HTTP/REST ┌──────────────────┐
│ Streamlit │ ──────────────► │ FastAPI │
│ Frontend │ │ Backend │
│ (Port 8501) │ ◄────────────── │ (Port 8000) │
└─────────────────┘ └──────────────────┘
│ │
│ │
▼ ▼
┌─────────────────┐ ┌──────────────────┐
│ Dashboard │ │ Data Layer │
│ Visualizations│ │ CSV Files │
└─────────────────┘ └──────────────────┘

text

## 🚀 Features

### Dashboard Capabilities
- **Overview Dashboard**: Key metrics comparison and growth trends
- **Feature Comparison**: Side-by-side feature matrix
- **Metrics Analysis**: Detailed performance analytics  
- **SWOT Analysis**: Strategic analysis for each platform
- **Raw Data Explorer**: Paginated data viewer with export options

### API Endpoints
- `GET /api/data` - Paginated raw data
- `GET /api/metrics` - Aggregated metrics by app
- `GET /api/features` - Feature comparison data
- `GET /api/swot/{app}` - SWOT analysis for specific app
- `GET /api/timeseries` - Time series growth data
- `POST /api/upload` - Upload CSV data
- `GET /api/export/metrics` - Export metrics as CSV

### Key Metrics Analyzed
- Average delivery time
- Average order value  
- Customer ratings
- Delivery fees
- Order volumes
- Discount patterns

## 🛠️ Technology Stack

- **Backend**: FastAPI 0.104.1, Python 3.10+
- **Frontend**: Streamlit 1.28.1
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **Testing**: Pytest
- **Containerization**: Docker, Docker Compose

## 📋 Prerequisites

- Python 3.10 or higher
- Docker and Docker Compose (for containerized deployment)
- 4GB RAM minimum
- 2GB disk space

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd food-delivery-analysis

# Build and start services
make build
make up

# Access the application
# Dashboard: http://localhost:8501
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs