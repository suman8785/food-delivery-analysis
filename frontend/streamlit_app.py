"""Streamlit frontend for Food Delivery Analysis"""
import streamlit as st
import pandas as pd
import plotly.express as px
from utils import (
    APIClient,
    create_metrics_comparison_chart,
    create_radar_chart,
    create_time_series_chart,
    generate_recommendations
)
import io

# Page configuration
st.set_page_config(
    page_title="Food Delivery Analysis Dashboard",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize API client
@st.cache_resource
def get_api_client():
    return APIClient()

api_client = get_api_client()

# Custom CSS for better styling
st.markdown(
    """
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .swot-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Main title
st.markdown(
    '<div class="main-header">🍕 Food Delivery Apps Competitive Analysis</div>',
    unsafe_allow_html=True,
)
st.markdown("**Analyzing Swiggy, Zomato, and Uber Eats in the Indian Market**")

# Sidebar
st.sidebar.header("📊 Dashboard Controls")

# Data upload section
st.sidebar.subheader("📤 Data Management")
uploaded_file = st.sidebar.file_uploader(
    "Upload CSV data",
    type="csv",
    help="Upload a CSV file to replace the current dataset",
)

if uploaded_file is not None:
    if st.sidebar.button("Upload Data"):
        with st.spinner("Uploading data..."):
            result = api_client.upload_file(uploaded_file)
            if result.get("success"):
                st.sidebar.success(f"✅ {result['message']}")
                st.sidebar.info(f"Processed {result['rows_processed']} rows")
                st.experimental_rerun()
            else:
                st.sidebar.error(f"❌ {result['message']}")

# Export options
st.sidebar.subheader("📥 Export Options")
if st.sidebar.button("Export Metrics CSV"):
    csv_data = api_client.export_metrics()
    if csv_data:
        st.sidebar.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="app_metrics.csv",
            mime="text/csv",
        )

# Filters
st.sidebar.subheader("🔍 Filters")
selected_apps = st.sidebar.multiselect(
    "Select Apps",
    ["Swiggy", "Zomato", "Uber Eats"],
    default=["Swiggy", "Zomato", "Uber Eats"],
)

# Main content
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📈 Overview Dashboard",
        "🔍 Feature Comparison",
        "📊 Metrics Analysis",
        "⚡ SWOT Analysis",
        "📋 Raw Data",
    ]
)

# Tab 1
with tab1:
    st.header("Market Overview")

    metrics_data = api_client.get_metrics()

    if metrics_data:
        filtered_metrics = [m for m in metrics_data if m["app"] in selected_apps]

        if filtered_metrics:
            col1, col2, col3 = st.columns(3)

            with col1:
                total_orders = sum([m["total_orders"] for m in filtered_metrics])
                st.metric("Total Orders", f"{total_orders:,}")

            with col2:
                avg_rating =sum([m["avg_rating"] for m in filtered_metrics]) / len(filtered_metrics)
                
                st.metric("Average Rating", f"{avg_rating:.2f}")

            with col3:
                avg_delivery_time = (
                    sum([m["avg_delivery_time"] for m in filtered_metrics])
                    / len(filtered_metrics)
                )
                st.metric("Avg Delivery Time", f"{avg_delivery_time:.1f} min")

            st.subheader("Key Metrics Comparison")
            metrics_chart = create_metrics_comparison_chart(filtered_metrics)
            st.plotly_chart(metrics_chart, use_container_width=True)

            st.subheader("Performance Radar Chart")
            radar_chart = create_radar_chart(filtered_metrics)
            st.plotly_chart(radar_chart, use_container_width=True)

            st.subheader("Growth Trends")
            timeseries_data = api_client.get_timeseries()
            if timeseries_data:
                time_chart = create_time_series_chart(timeseries_data)
                st.plotly_chart(time_chart, use_container_width=True)

            st.subheader("📝 Strategic Recommendations")
            recommendations = generate_recommendations(filtered_metrics)
            st.markdown(recommendations)

        else:
            st.warning("No data available for selected apps.")
    else:
        st.error("Failed to load metrics data. Please check if the backend is running.")

# Tab 2
with tab2:
    st.header("Feature Comparison Matrix")

    features_data = api_client.get_features()
    if features_data:
        filtered_features = [f for f in features_data if f["app"] in selected_apps]

        if filtered_features:
            feature_df_data = []
            all_features = set()

            for app_features in filtered_features:
                all_features.update(app_features["features"].keys())

            for feature in sorted(all_features):
                row = {"Feature": feature}
                for app_features in filtered_features:
                    app_name = app_features["app"]
                    feature_value = app_features["features"].get(feature, "N/A")
                    row[app_name] = feature_value
                feature_df_data.append(row)

            if feature_df_data:
                feature_df = pd.DataFrame(feature_df_data)
                st.dataframe(feature_df, use_container_width=True)

                st.subheader("Feature Analysis")

                feature_counts = {}
                for app_features in filtered_features:
                    app_name = app_features["app"]
                    count = sum(
                        1
                        for v in app_features["features"].values()
                        if v not in ["N/A", "", None]
                    )
                    feature_counts[app_name] = count

                fig_features = px.bar(
                    x=list(feature_counts.keys()),
                    y=list(feature_counts.values()),
                    title="Feature Count by App",
                    labels={"x": "App", "y": "Number of Features"},
                )
                st.plotly_chart(fig_features, use_container_width=True)

        else:
            st.warning("No feature data available for selected apps.")
    else:
        st.error("Failed to load feature comparison data.")

# Tab 3
with tab3:
    st.header("Detailed Metrics Analysis")

    if metrics_data:
        filtered_metrics = [m for m in metrics_data if m["app"] in selected_apps]

        if filtered_metrics:
            metrics_df = pd.DataFrame(filtered_metrics)

            st.subheader("Metrics Summary Table")
            st.dataframe(metrics_df, use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                fig_delivery = px.bar(
                    metrics_df,
                    x="app",
                    y="avg_delivery_time",
                    title="Average Delivery Time (minutes)",
                    color="app",
                )
                st.plotly_chart(fig_delivery, use_container_width=True)

                fig_rating = px.bar(
                    metrics_df,
                    x="app",
                    y="avg_rating",
                    title="Average Customer Rating",
                    color="app",
                )
                st.plotly_chart(fig_rating, use_container_width=True)

            with col2:
                fig_value = px.bar(
                    metrics_df,
                    x="app",
                    y="avg_order_value",
                    title="Average Order Value (₹)",
                    color="app",
                )
                st.plotly_chart(fig_value, use_container_width=True)

                fig_fee = px.bar(
                    metrics_df,
                    x="app",
                    y="avg_delivery_fee",
                    title="Average Delivery Fee (₹)",
                    color="app",
                )
                st.plotly_chart(fig_fee, use_container_width=True)

            st.subheader("Market Share (by Order Volume)")
            fig_market = px.pie(
                metrics_df,
                values="total_orders",
                names="app",
                title="Market Share by Order Volume",
            )
            st.plotly_chart(fig_market, use_container_width=True)
        else:
            st.warning("No metrics available for selected apps.")
    else:
        st.error("Failed to load metrics data.")

# Tab 4
with tab4:
    st.header("SWOT Analysis")

    selected_app_swot = st.selectbox(
        "Select App for SWOT Analysis",
        options=selected_apps,
        index=0 if selected_apps else 0,
    )

    if selected_app_swot:
        swot_data = api_client.get_swot(selected_app_swot)

        if swot_data:
            st.subheader(f"SWOT Analysis: {selected_app_swot}")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown('<div class="swot-section">', unsafe_allow_html=True)
                st.markdown("**💪 Strengths**")
                for strength in swot_data.get("strengths", []):
                    st.markdown(f"• {strength}")
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown('<div class="swot-section">', unsafe_allow_html=True)
                st.markdown("**🚀 Opportunities**")
                for opportunity in swot_data.get("opportunities", []):
                    st.markdown(f"• {opportunity}")
                st.markdown("</div>", unsafe_allow_html=True)

            with col2:
                st.markdown('<div class="swot-section">', unsafe_allow_html=True)
                st.markdown("**⚠️ Weaknesses**")
                for weakness in swot_data.get("weaknesses", []):
                    st.markdown(f"• {weakness}")
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown('<div class="swot-section">', unsafe_allow_html=True)
                st.markdown("**⚡ Threats**")
                for threat in swot_data.get("threats", []):
                    st.markdown(f"• {threat}")
                st.markdown("</div>", unsafe_allow_html=True)

            st.subheader("SWOT Summary")
            st.info(
                f"""
                **{selected_app_swot}** shows {len(swot_data.get('strengths', []))} key strengths 
                and {len(swot_data.get('opportunities', []))} growth opportunities, while facing 
                {len(swot_data.get('weaknesses', []))} areas for improvement and 
                {len(swot_data.get('threats', []))} competitive threats.
                """
            )
        else:
            st.error(f"Failed to load SWOT analysis for {selected_app_swot}")

# Tab 5
with tab5:
    st.header("Raw Data Explorer")

    col1, col2, col3 = st.columns(3)

    with col1:
        page = st.number_input("Page", min_value=1, value=1)

    with col2:
        per_page = st.selectbox("Items per page", [10, 25, 50, 100], index=1)

    with col3:
        if st.button("Refresh Data"):
            st.experimental_rerun()

    raw_data = api_client.get_data(page=page, per_page=per_page)

    if raw_data and raw_data["data"]:
        st.info(
            f"Showing page {raw_data['page']} of {raw_data['total_pages']} "
            f"({raw_data['total']} total records)"
        )

        df = pd.DataFrame(raw_data["data"])

        if selected_apps:
            df = df[df["app"].isin(selected_apps)]

        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False)
        st.download_button(
            label="Download Current Page as CSV",
            data=csv,
            file_name=f"raw_data_page_{page}.csv",
            mime="text/csv",
        )

        if not df.empty:
            st.subheader("Data Summary")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Records", len(df))

            with col2:
                if "order_value" in df.columns:
                    avg_order = df["order_value"].mean()
                    st.metric("Avg Order Value", f"₹{avg_order:.2f}")

            with col3:
                if "delivery_time_min" in df.columns:
                    avg_delivery = df["delivery_time_min"].mean()
                    st.metric("Avg Delivery Time", f"{avg_delivery:.1f} min")

            with col4:
                if "rating" in df.columns:
                    avg_rating = df["rating"].mean()
                    st.metric("Avg Rating", f"{avg_rating:.2f}")
    else:
        st.error("Failed to load raw data or no data available.")

# Footer
st.markdown("---")
st.markdown(
    """
Food Delivery Competitive Analysis Dashboard |
Built with Streamlit & FastAPI |
API Status
""",
    unsafe_allow_html=True,
)
