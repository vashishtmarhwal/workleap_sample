"""
Streamlit Dashboard for GTM Outbound Impact Analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os
from datetime import datetime
import json

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from impact_analysis import OutboundImpactAnalyzer
from visualizations import GTMVisualizationSuite
from data_cleaning import DataCleaner

# Page configuration
st.set_page_config(
    page_title="GTM Outbound Impact Analysis",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
<style>
    .metric-container {
        background-color: #f0f2f6;
        color: #1f1f1f;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .insight-box {
        background-color: #e8f4f8;
        color: #1f1f1f;
        padding: 1rem;
        border-left: 4px solid #1f77b4;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
    .recommendation-box {
        background-color: #f0f8f0;
        color: #1f1f1f;
        padding: 1rem;
        border-left: 4px solid #2ca02c;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        color: #1f1f1f;
        padding: 1rem;
        border-left: 4px solid #ffc107;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }

    /* Dark mode support */
    @media (prefers-color-scheme: dark) {
        .metric-container {
            background-color: #2d3748;
            color: #e2e8f0;
        }
        .insight-box {
            background-color: #1a365d;
            color: #e2e8f0;
        }
        .recommendation-box {
            background-color: #1a2e1a;
            color: #e2e8f0;
        }
        .warning-box {
            background-color: #744210;
            color: #e2e8f0;
        }
    }

    /* Streamlit dark theme specific overrides */
    [data-testid="stAppViewContainer"][data-theme="dark"] .metric-container {
        background-color: #2d3748;
        color: #e2e8f0;
    }
    [data-testid="stAppViewContainer"][data-theme="dark"] .insight-box {
        background-color: #1a365d;
        color: #e2e8f0;
    }
    [data-testid="stAppViewContainer"][data-theme="dark"] .recommendation-box {
        background-color: #1a2e1a;
        color: #e2e8f0;
    }
    [data-testid="stAppViewContainer"][data-theme="dark"] .warning-box {
        background-color: #744210;
        color: #e2e8f0;
    }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def load_analysis_data():
    """Load and cache analysis data"""
    try:
        analyzer = OutboundImpactAnalyzer()

        # Try to load cached analysis results first
        try:
            # Get project root directory (gtm-outbound-analysis)
            current_dir = os.path.dirname(
                os.path.abspath(__file__)
            )  # dashboard directory
            project_root = os.path.dirname(
                current_dir
            )  # gtm-outbound-analysis directory
            results_path = os.path.join(
                project_root, "results", "impact_analysis_results.json"
            )

            with open(results_path, "r") as f:
                analysis_results = json.load(f)
            st.success("Loaded cached analysis results")
        except FileNotFoundError:
            st.info("Running fresh analysis...")
            analysis_results = analyzer.run_comprehensive_analysis()

        # Load datasets
        enriched_accounts, clean_outbound, matched_outbound = analyzer.load_clean_data()

        return analysis_results, enriched_accounts, clean_outbound, matched_outbound

    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None, None, None, None


def create_sidebar_filters(enriched_accounts):
    """Create sidebar filters for data exploration"""
    st.sidebar.header("Filters")

    # Industry filter
    industries = ["All"] + sorted(
        enriched_accounts["industry_normalized"].unique().tolist()
    )
    selected_industries = st.sidebar.multiselect(
        "Industry", industries, default=["All"]
    )

    # Company size filter
    company_sizes = ["All"] + sorted(
        enriched_accounts["company_size"].unique().tolist()
    )
    selected_sizes = st.sidebar.multiselect(
        "Company Size", company_sizes, default=["All"]
    )

    # Country/Region filter
    countries = ["All"] + sorted(enriched_accounts["country"].unique().tolist())
    selected_countries = st.sidebar.multiselect("Region", countries, default=["All"])

    # Employee count range
    min_employees = int(enriched_accounts["employee_count"].min())
    max_employees = int(enriched_accounts["employee_count"].max())

    employee_range = st.sidebar.slider(
        "Employee Count Range",
        min_value=min_employees,
        max_value=max_employees,
        value=(min_employees, max_employees),
        step=10,
    )

    # ARR range
    min_arr = float(enriched_accounts["arr"].min())
    max_arr = float(enriched_accounts["arr"].max())

    arr_range = st.sidebar.slider(
        "ARR Range ($)",
        min_value=min_arr,
        max_value=max_arr,
        value=(min_arr, max_arr),
        step=1000.0,
        format="$%.0f",
    )

    # Outbound activity filter
    outbound_filter = st.sidebar.radio(
        "Outbound Activity",
        options=["All Companies", "With Outbound Only", "Without Outbound Only"],
        index=0,
    )

    return {
        "industries": selected_industries,
        "sizes": selected_sizes,
        "countries": selected_countries,
        "employee_range": employee_range,
        "arr_range": arr_range,
        "outbound_filter": outbound_filter,
    }


def apply_filters(enriched_accounts, filters):
    """Apply selected filters to the dataset"""
    filtered_data = enriched_accounts.copy()

    # Industry filter
    if "All" not in filters["industries"] and len(filters["industries"]) > 0:
        filtered_data = filtered_data[
            filtered_data["industry_normalized"].isin(filters["industries"])
        ]

    # Company size filter
    if "All" not in filters["sizes"] and len(filters["sizes"]) > 0:
        filtered_data = filtered_data[
            filtered_data["company_size"].isin(filters["sizes"])
        ]

    # Country filter
    if "All" not in filters["countries"] and len(filters["countries"]) > 0:
        filtered_data = filtered_data[
            filtered_data["country"].isin(filters["countries"])
        ]

    # Employee range filter
    filtered_data = filtered_data[
        (filtered_data["employee_count"] >= filters["employee_range"][0])
        & (filtered_data["employee_count"] <= filters["employee_range"][1])
    ]

    # ARR range filter
    filtered_data = filtered_data[
        (filtered_data["arr"] >= filters["arr_range"][0])
        & (filtered_data["arr"] <= filters["arr_range"][1])
    ]

    # Outbound activity filter
    if filters["outbound_filter"] == "With Outbound Only":
        filtered_data = filtered_data[filtered_data["has_outbound_activity"] == True]
    elif filters["outbound_filter"] == "Without Outbound Only":
        filtered_data = filtered_data[filtered_data["has_outbound_activity"] == False]

    return filtered_data


def display_executive_summary(analysis_results):
    """Display executive summary metrics"""
    st.header("Executive Summary")

    exec_summary = analysis_results.get("executive_summary", {})

    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)

    data_overview = analysis_results.get("data_overview", {})
    roi_analysis = analysis_results.get("roi_analysis", {})

    with col1:
        total_companies = data_overview.get("total_companies", 0)
        st.metric("Total Companies", f"{total_companies:,}")

    with col2:
        outbound_companies = data_overview.get("companies_with_outbound", 0)
        coverage_rate = data_overview.get("outbound_coverage_rate", 0)
        st.metric(
            "Outbound Coverage", f"{outbound_companies:,}", f"{coverage_rate*100:.1f}%"
        )

    with col3:
        if "overall_metrics" in roi_analysis:
            overall_roi = roi_analysis["overall_metrics"]["overall_roi"] * 100
            roi_delta = "High" if overall_roi > 100 else "Medium" if overall_roi > 0 else "Low"
            st.metric("Campaign ROI", f"{overall_roi:.1f}%", roi_delta)
        else:
            st.metric("Campaign ROI", "N/A")

    with col4:
        if "acquisition_metrics" in roi_analysis:
            ltv_cac = roi_analysis["acquisition_metrics"]["ltv_cac_ratio"]
            ltv_delta = "Good" if ltv_cac > 3 else "Fair" if ltv_cac > 1 else "Poor"
            st.metric("LTV:CAC Ratio", f"{ltv_cac:.1f}x", ltv_delta)
        else:
            st.metric("LTV:CAC Ratio", "N/A")

    # Key findings
    if exec_summary.get("key_findings"):
        st.subheader("Key Findings")
        for i, finding in enumerate(exec_summary["key_findings"][:5], 1):
            st.markdown(f"**{i}.** {finding}")

    # Recommendations
    if exec_summary.get("recommendations"):
        st.subheader("Priority Recommendations")
        for i, rec in enumerate(exec_summary["recommendations"][:5], 1):
            st.markdown(
                f"""
            <div class="recommendation-box">
                <strong>{i}.</strong> {rec}
            </div>
            """,
                unsafe_allow_html=True,
            )


def display_segment_analysis(filtered_data):
    """Display segment-wise analysis"""
    st.header("Segment Performance Analysis")

    # Industry performance
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Performance by Industry")
        industry_performance = (
            filtered_data.groupby("industry_normalized")
            .agg(
                {
                    "arr": "mean",
                    "total_emails_sent": "mean",
                    "engagement_score": "mean",
                    "company_name": "count",
                }
            )
            .round(2)
        )
        industry_performance.columns = [
            "Avg ARR",
            "Avg Emails Sent",
            "Avg Engagement Score",
            "Company Count",
        ]

        # Sort by ARR
        industry_performance = industry_performance.sort_values(
            "Avg ARR", ascending=False
        )

        fig = px.bar(
            x=industry_performance.index,
            y=industry_performance["Avg ARR"],
            title="Average ARR by Industry",
            labels={"x": "Industry", "y": "Average ARR ($)"},
        )
        fig.update_layout(xaxis_tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(industry_performance, use_container_width=True)

    with col2:
        st.subheader("Performance by Company Size")
        size_performance = (
            filtered_data.groupby("company_size")
            .agg(
                {
                    "arr": "mean",
                    "total_emails_sent": "mean",
                    "engagement_score": "mean",
                    "company_name": "count",
                }
            )
            .round(2)
        )
        size_performance.columns = [
            "Avg ARR",
            "Avg Emails Sent",
            "Avg Engagement Score",
            "Company Count",
        ]

        # Sort by natural company size order
        size_order = [
            "Small (1-50)",
            "Medium (51-250)",
            "Large (251-1000)",
            "Enterprise (1000+)",
            "Unknown",
        ]
        size_performance = size_performance.reindex(
            [s for s in size_order if s in size_performance.index]
        )

        fig = px.bar(
            x=size_performance.index,
            y=size_performance["Avg ARR"],
            title="Average ARR by Company Size",
            labels={"x": "Company Size", "y": "Average ARR ($)"},
        )
        fig.update_layout(xaxis_tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(size_performance, use_container_width=True)


def display_outbound_impact_metrics(filtered_data, analysis_results):
    """Display outbound impact metrics"""
    st.header("Outbound Impact Metrics")

    # Filter to companies with outbound activity
    outbound_companies = filtered_data[filtered_data["has_outbound_activity"] == True]
    non_outbound_companies = filtered_data[
        filtered_data["has_outbound_activity"] == False
    ]

    # Comparison metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("Volume Metrics")
        if len(outbound_companies) > 0:
            total_emails = outbound_companies["total_emails_sent"].sum()
            total_opens = outbound_companies["total_opens"].sum()
            total_replies = outbound_companies["total_replies"].sum()

            st.metric("Total Emails Sent", f"{total_emails:,}")
            st.metric("Total Opens", f"{total_opens:,}")
            st.metric("Total Replies", f"{total_replies:,}")
        else:
            st.info("No outbound companies in filtered data")

    with col2:
        st.subheader("Engagement Rates")
        if len(outbound_companies) > 0:
            avg_open_rate = outbound_companies["open_rate"].mean()
            avg_click_rate = outbound_companies["click_rate"].mean()
            avg_reply_rate = outbound_companies["reply_rate"].mean()

            st.metric("Average Open Rate", f"{avg_open_rate*100:.1f}%")
            st.metric("Average Click Rate", f"{avg_click_rate*100:.1f}%")
            st.metric("Average Reply Rate", f"{avg_reply_rate*100:.1f}%")

    with col3:
        st.subheader("Business Impact")
        if len(outbound_companies) > 0 and len(non_outbound_companies) > 0:
            outbound_avg_arr = outbound_companies["arr"].mean()
            non_outbound_avg_arr = non_outbound_companies["arr"].mean()
            arr_lift = outbound_avg_arr - non_outbound_avg_arr
            arr_lift_pct = (
                (arr_lift / non_outbound_avg_arr) * 100
                if non_outbound_avg_arr > 0
                else 0
            )

            st.metric("Avg ARR (With Outbound)", f"${outbound_avg_arr:,.0f}")
            st.metric("Avg ARR (Without Outbound)", f"${non_outbound_avg_arr:,.0f}")
            st.metric("ARR Lift", f"${arr_lift:,.0f}", f"{arr_lift_pct:.1f}%")
        elif len(outbound_companies) > 0:
            outbound_avg_arr = outbound_companies["arr"].mean()
            st.metric("Avg ARR (With Outbound)", f"${outbound_avg_arr:,.0f}")
            st.info("No companies without outbound for comparison")

    # Engagement quality analysis
    if len(outbound_companies) > 0:
        st.subheader("Engagement Quality Distribution")

        # Create engagement buckets
        outbound_companies_copy = outbound_companies.copy()
        outbound_companies_copy["engagement_bucket"] = pd.cut(
            outbound_companies_copy["engagement_score"],
            bins=4,
            labels=["Low", "Medium-Low", "Medium-High", "High"],
        )

        col1, col2 = st.columns(2)

        with col1:
            # Distribution pie chart
            bucket_counts = outbound_companies_copy["engagement_bucket"].value_counts()
            fig = px.pie(
                values=bucket_counts.values,
                names=bucket_counts.index,
                title="Companies by Engagement Quality",
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # ARR by engagement bucket
            bucket_arr = outbound_companies_copy.groupby("engagement_bucket")[
                "arr"
            ].mean()
            fig = px.bar(
                x=bucket_arr.index,
                y=bucket_arr.values,
                title="Average ARR by Engagement Quality",
                labels={"x": "Engagement Bucket", "y": "Average ARR ($)"},
            )
            st.plotly_chart(fig, use_container_width=True)


def display_interactive_visualizations(analysis_results, filtered_data):
    """Display interactive visualizations"""
    st.header("Interactive Visualizations")

    # Visualization selection
    viz_options = [
        "Correlation Heatmap",
        "ROI Analysis",
        "Segment Performance Heatmap",
        "Engagement vs ARR Scatter",
        "Campaign Performance Trends",
    ]

    selected_viz = st.selectbox("Select Visualization", viz_options)

    if selected_viz == "Correlation Heatmap":
        st.subheader("Correlation Analysis")

        # Numeric columns for correlation
        numeric_cols = [
            "arr",
            "total_emails_sent",
            "open_rate",
            "click_rate",
            "reply_rate",
            "engagement_score",
            "employee_count",
            "logins_last_30d",
            "feature_event_count",
        ]

        # Filter to available columns
        available_cols = [col for col in numeric_cols if col in filtered_data.columns]
        corr_matrix = filtered_data[available_cols].corr()

        fig = px.imshow(
            corr_matrix,
            title="Correlation Matrix: Business Metrics vs Outbound Metrics",
            color_continuous_scale="RdBu",
            aspect="auto",
        )
        st.plotly_chart(fig, use_container_width=True)

        # Show strongest correlations with ARR
        arr_corrs = corr_matrix["arr"].sort_values(key=abs, ascending=False)
        st.subheader("Strongest Correlations with ARR")
        for metric, corr in arr_corrs.items():
            if metric != "arr":
                correlation_strength = (
                    "Strong"
                    if abs(corr) > 0.5
                    else "Moderate" if abs(corr) > 0.3 else "Weak"
                )
                direction = "Positive" if corr > 0 else "Negative"
                st.write(
                    f"**{metric}**: {corr:.3f} ({correlation_strength} {direction})"
                )

    elif selected_viz == "ROI Analysis":
        if "roi_analysis" in analysis_results:
            roi_results = analysis_results["roi_analysis"]

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Cost vs Revenue")
                if "overall_metrics" in roi_results:
                    cost = roi_results["overall_metrics"]["total_campaign_cost"]
                    revenue = roi_results["overall_metrics"]["total_attributed_arr"]

                    fig = go.Figure(
                        data=[
                            go.Bar(
                                name="Cost",
                                x=["Campaign"],
                                y=[cost],
                                marker_color="red",
                            ),
                            go.Bar(
                                name="Revenue",
                                x=["Campaign"],
                                y=[revenue],
                                marker_color="green",
                            ),
                        ]
                    )
                    fig.update_layout(
                        title="Campaign Cost vs Attributed Revenue", barmode="group"
                    )
                    st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.subheader("ROI by Segment")
                if (
                    "segment_roi" in roi_results
                    and "industry_normalized" in roi_results["segment_roi"]
                ):
                    segment_data = roi_results["segment_roi"]["industry_normalized"]

                    industries = list(segment_data.keys())
                    rois = [segment_data[ind]["roi"] * 100 for ind in industries]

                    fig = px.bar(
                        x=industries,
                        y=rois,
                        title="ROI by Industry (%)",
                        labels={"x": "Industry", "y": "ROI (%)"},
                    )
                    fig.add_hline(
                        y=100,
                        line_dash="dash",
                        line_color="red",
                        annotation_text="Break-even",
                    )
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("ROI analysis data not available")

    elif selected_viz == "Segment Performance Heatmap":
        st.subheader("Industry vs Company Size Performance")

        # Create pivot table for heatmap
        outbound_data = filtered_data[filtered_data["has_outbound_activity"] == True]

        if len(outbound_data) > 0:
            heatmap_data = outbound_data.pivot_table(
                index="industry_normalized",
                columns="company_size",
                values="arr",
                aggfunc="mean",
            ).fillna(0)

            fig = px.imshow(
                heatmap_data,
                title="Average ARR by Industry and Company Size",
                color_continuous_scale="Blues",
                aspect="auto",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Show data table
            st.subheader("Detailed Performance Data")
            st.dataframe(heatmap_data.round(0).astype(int), use_container_width=True)
        else:
            st.info("No outbound companies in filtered data for heatmap")

    elif selected_viz == "Engagement vs ARR Scatter":
        st.subheader("Engagement Quality vs Business Results")

        outbound_data = filtered_data[filtered_data["has_outbound_activity"] == True]

        if len(outbound_data) > 0:
            fig = px.scatter(
                outbound_data,
                x="engagement_score",
                y="arr",
                size="total_emails_sent",
                color="industry_normalized",
                title="Engagement Score vs ARR (Size = Email Volume)",
                labels={
                    "engagement_score": "Engagement Score",
                    "arr": "ARR ($)",
                    "industry_normalized": "Industry",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

            # Correlation analysis
            if len(outbound_data) > 10:
                correlation = outbound_data["engagement_score"].corr(
                    outbound_data["arr"]
                )
                st.info(
                    f"Correlation between Engagement Score and ARR: {correlation:.3f}"
                )
        else:
            st.info("No outbound companies in filtered data for scatter plot")


def display_actionable_insights(analysis_results, filtered_data):
    """Display actionable insights and patterns"""
    st.header("Actionable Insights & Patterns")

    # Compile insights from analysis
    insights = []
    recommendations = []

    # From analysis results
    if "executive_summary" in analysis_results:
        exec_summary = analysis_results["executive_summary"]
        insights.extend(exec_summary.get("key_findings", []))
        recommendations.extend(exec_summary.get("recommendations", []))

    # From filtered data analysis
    outbound_companies = filtered_data[filtered_data["has_outbound_activity"] == True]

    if len(outbound_companies) > 0:
        # Top performing segments
        industry_performance = (
            outbound_companies.groupby("industry_normalized")["arr"]
            .mean()
            .sort_values(ascending=False)
        )
        if len(industry_performance) > 0:
            top_industry = industry_performance.index[0]
            top_arr = industry_performance.iloc[0]
            insights.append(
                f"Top performing industry: {top_industry} with average ARR of ${top_arr:,.0f}"
            )

        # Engagement patterns
        high_engagement = outbound_companies[
            outbound_companies["engagement_score"]
            > outbound_companies["engagement_score"].quantile(0.8)
        ]
        if len(high_engagement) > 0:
            high_eng_arr = high_engagement["arr"].mean()
            low_eng_arr = outbound_companies[
                outbound_companies["engagement_score"]
                <= outbound_companies["engagement_score"].quantile(0.2)
            ]["arr"].mean()
            if high_eng_arr > low_eng_arr:
                lift = ((high_eng_arr - low_eng_arr) / low_eng_arr) * 100
                insights.append(
                    f"High engagement companies show {lift:.0f}% higher ARR than low engagement companies"
                )

    # Display insights
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Key Patterns Identified")
        for i, insight in enumerate(insights[:8], 1):
            st.markdown(
                f"""
            <div class="insight-box">
                <strong>{i}.</strong> {insight}
            </div>
            """,
                unsafe_allow_html=True,
            )

    with col2:
        st.subheader("Recommended Actions")
        for i, rec in enumerate(recommendations[:6], 1):
            st.markdown(
                f"""
            <div class="recommendation-box">
                <strong>{i}.</strong> {rec}
            </div>
            """,
                unsafe_allow_html=True,
            )

    # Performance benchmarks
    st.subheader("Performance Benchmarks")

    if len(outbound_companies) > 0:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("**Engagement Benchmarks**")
            st.write(
                f"• Open Rate: {outbound_companies['open_rate'].quantile(0.75)*100:.1f}% (75th percentile)"
            )
            st.write(
                f"• Click Rate: {outbound_companies['click_rate'].quantile(0.75)*100:.1f}% (75th percentile)"
            )
            st.write(
                f"• Reply Rate: {outbound_companies['reply_rate'].quantile(0.75)*100:.1f}% (75th percentile)"
            )

        with col2:
            st.markdown("**ARR Benchmarks**")
            st.write(f"• Median ARR: ${outbound_companies['arr'].median():,.0f}")
            st.write(f"• Top 25% ARR: ${outbound_companies['arr'].quantile(0.75):,.0f}")
            st.write(f"• Top 10% ARR: ${outbound_companies['arr'].quantile(0.9):,.0f}")

        with col3:
            st.markdown("**Campaign Benchmarks**")
            st.write(
                f"• Median Emails/Company: {outbound_companies['total_emails_sent'].median():.0f}"
            )
            st.write(
                f"• Top 25% Volume: {outbound_companies['total_emails_sent'].quantile(0.75):.0f}"
            )
            st.write(
                f"• Engagement Score Target: {outbound_companies['engagement_score'].quantile(0.75):.3f}"
            )


def main():
    """Main Streamlit application"""
    st.title("GTM Outbound Impact Analysis Dashboard")
    st.markdown("**Comprehensive analysis of outbound campaign effectiveness on ARR**")

    # Load data
    with st.spinner("Loading analysis data..."):
        analysis_results, enriched_accounts, clean_outbound, matched_outbound = (
            load_analysis_data()
        )

    if analysis_results is None:
        st.error(
            "Failed to load analysis data. Please check data files and try again."
        )
        st.stop()

    # Sidebar filters
    filters = create_sidebar_filters(enriched_accounts)

    # Apply filters
    filtered_data = apply_filters(enriched_accounts, filters)

    # Show filter results
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        f"**Filtered Results:** {len(filtered_data):,} / {len(enriched_accounts):,} companies"
    )

    if len(filtered_data) == 0:
        st.warning(
            "No companies match the selected filters. Please adjust your selection."
        )
        st.stop()

    # Main dashboard tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Executive Summary",
            "Segment Analysis",
            "Outbound Impact",
            "Interactive Viz",
            "Insights & Actions",
        ]
    )

    with tab1:
        display_executive_summary(analysis_results)

    with tab2:
        display_segment_analysis(filtered_data)

    with tab3:
        display_outbound_impact_metrics(filtered_data, analysis_results)

    with tab4:
        display_interactive_visualizations(analysis_results, filtered_data)

    with tab5:
        display_actionable_insights(analysis_results, filtered_data)

    # Footer
    st.markdown("---")
    st.markdown(
        f"**Dashboard generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    st.markdown(
        "**Data sources:** Account data, Outbound campaign data | **Analysis:** Correlation, Statistical testing, ROI modeling"
    )


if __name__ == "__main__":
    main()
