"""
Visualization functions for GTM outbound impact analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, List, Optional, Tuple, Any
import logging

logger = logging.getLogger(__name__)

# Set style defaults
plt.style.use("seaborn-v0_8")
sns.set_palette("husl")


class GTMVisualizationSuite:
    """Comprehensive visualization suite for GTM outbound analysis"""

    def __init__(self, figsize: Tuple[int, int] = (12, 8)):
        self.figsize = figsize
        self.color_palette = [
            "#1f77b4",
            "#ff7f0e",
            "#2ca02c",
            "#d62728",
            "#9467bd",
            "#8c564b",
            "#e377c2",
            "#7f7f7f",
            "#bcbd22",
            "#17becf",
        ]

    def create_arr_impact_summary(self, analysis_results: Dict) -> go.Figure:
        """
        Create executive summary dashboard showing key ARR impact metrics

        Args:
            analysis_results: Complete analysis results from OutboundImpactAnalyzer

        Returns:
            Plotly figure with summary metrics
        """
        logger.info("Creating ARR impact summary dashboard...")

        fig = make_subplots(
            rows=2,
            cols=3,
            subplot_titles=(
                "ARR Distribution",
                "Outbound vs No-Outbound ARR",
                "ROI Performance",
                "Engagement Quality Impact",
                "Campaign Volume vs ARR",
                "Key Metrics",
            ),
            specs=[
                [
                    {"secondary_y": False},
                    {"secondary_y": False},
                    {"secondary_y": False},
                ],
                [
                    {"secondary_y": False},
                    {"secondary_y": False},
                    {"secondary_y": False},
                ],
            ],
        )

        # Extract data
        data_overview = analysis_results.get("data_overview", {})
        roi_analysis = analysis_results.get("roi_analysis", {})
        comparison = analysis_results.get("outbound_comparison", {})

        # 1. ARR Distribution (placeholder - would need actual data)
        fig.add_trace(
            go.Bar(
                x=["Companies with Outbound", "Companies without Outbound"],
                y=[
                    data_overview.get("companies_with_outbound", 0),
                    data_overview.get("total_companies", 0)
                    - data_overview.get("companies_with_outbound", 0),
                ],
                name="Company Count",
                marker_color=["#2ca02c", "#d62728"],
            ),
            row=1,
            col=1,
        )

        # 2. Outbound vs No-Outbound ARR comparison
        if (
            "statistical_tests" in comparison
            and "arr" in comparison["statistical_tests"]
        ):
            arr_data = comparison["statistical_tests"]["arr"]
            fig.add_trace(
                go.Bar(
                    x=["With Outbound", "Without Outbound"],
                    y=[
                        arr_data["with_outbound_mean"],
                        arr_data["without_outbound_mean"],
                    ],
                    name="Average ARR",
                    marker_color=["#1f77b4", "#ff7f0e"],
                ),
                row=1,
                col=2,
            )

        # 3. ROI Performance Bar Chart
        if "overall_metrics" in roi_analysis:
            overall_roi = roi_analysis["overall_metrics"]["overall_roi"] * 100
            roi_color = (
                "green" if overall_roi > 100 else "orange" if overall_roi > 0 else "red"
            )

            fig.add_trace(
                go.Bar(
                    x=["ROI"],
                    y=[overall_roi],
                    name="Overall ROI (%)",
                    marker_color=roi_color,
                    text=[f"{overall_roi:.1f}%"],
                    textposition="auto",
                ),
                row=1,
                col=3,
            )

            # Add break-even line
            fig.add_hline(
                y=100,
                line=dict(color="red", dash="dash"),
                annotation_text="Break-even",
                row=1,
                col=3,
            )

        # 4. Engagement Quality (placeholder structure)
        engagement_categories = ["Low", "Medium", "High"]
        engagement_arr = [45000, 62000, 89000]  # Example data

        fig.add_trace(
            go.Scatter(
                x=engagement_categories,
                y=engagement_arr,
                mode="lines+markers",
                name="ARR by Engagement",
                line=dict(color="#2ca02c", width=3),
                marker=dict(size=8),
            ),
            row=2,
            col=1,
        )

        # 5. Campaign Volume vs ARR scatter (placeholder)
        fig.add_trace(
            go.Scatter(
                x=[10, 50, 100, 200, 500],
                y=[30000, 45000, 68000, 85000, 120000],
                mode="markers",
                name="Volume vs ARR",
                marker=dict(size=10, color="#ff7f0e"),
            ),
            row=2,
            col=2,
        )

        # 6. Key metrics table
        metrics_data = analysis_results.get("executive_summary", {}).get(
            "metrics_snapshot", {}
        )
        if metrics_data:
            metrics_text = "<br>".join(
                [
                    f"{k}: {v:,.0f}" if isinstance(v, (int, float)) else f"{k}: {v}"
                    for k, v in metrics_data.items()
                ]
            )
        else:
            metrics_text = "Metrics loading..."

        fig.add_trace(
            go.Scatter(
                x=[0.5],
                y=[0.5],
                mode="text",
                text=metrics_text,
                textfont=dict(size=12),
                showlegend=False,
            ),
            row=2,
            col=3,
        )

        fig.update_layout(
            title="GTM Outbound Impact Analysis - Executive Dashboard",
            height=800,
            showlegend=False,
        )

        return fig

    def create_conversion_funnel(self, matched_outbound: pd.DataFrame) -> go.Figure:
        """
        Create outbound conversion funnel visualization

        Args:
            matched_outbound: Matched outbound dataset

        Returns:
            Plotly funnel chart
        """
        logger.info("Creating conversion funnel visualization...")

        # Calculate funnel metrics
        total_emails = len(matched_outbound)
        total_opens = matched_outbound["opened"].sum()
        total_clicks = matched_outbound["clicked"].sum()
        total_replies = matched_outbound["replied"].sum()

        # Estimate downstream metrics (would need actual data in production)
        estimated_meetings = int(total_replies * 0.3)  # 30% of replies lead to meetings
        estimated_opportunities = int(
            estimated_meetings * 0.4
        )  # 40% of meetings become opportunities
        estimated_closed_won = int(estimated_opportunities * 0.2)  # 20% close rate

        fig = go.Figure(
            go.Funnel(
                y=[
                    "Emails Sent",
                    "Emails Opened",
                    "Emails Clicked",
                    "Emails Replied",
                    "Meetings Booked",
                    "Opportunities Created",
                    "Deals Closed",
                ],
                x=[
                    total_emails,
                    total_opens,
                    total_clicks,
                    total_replies,
                    estimated_meetings,
                    estimated_opportunities,
                    estimated_closed_won,
                ],
                textinfo="value+percent initial+percent previous",
                marker_color=[
                    "#1f77b4",
                    "#ff7f0e",
                    "#2ca02c",
                    "#d62728",
                    "#9467bd",
                    "#8c564b",
                    "#e377c2",
                ],
            )
        )

        fig.update_layout(
            title="Outbound Campaign Conversion Funnel", height=600, font=dict(size=14)
        )

        return fig

    def create_segment_performance_heatmap(
        self, enriched_accounts: pd.DataFrame
    ) -> go.Figure:
        """
        Create heatmap showing performance by industry and company size

        Args:
            enriched_accounts: Enriched account dataset

        Returns:
            Plotly heatmap
        """
        logger.info("Creating segment performance heatmap...")

        # Filter to companies with outbound activity
        outbound_companies = enriched_accounts[
            enriched_accounts["has_outbound_activity"] 
        ].copy()

        # Create pivot table for heatmap
        heatmap_data = outbound_companies.pivot_table(
            index="industry_normalized",
            columns="company_size",
            values="arr",
            aggfunc="mean",
        ).fillna(0)

        fig = go.Figure(
            data=go.Heatmap(
                z=heatmap_data.values,
                x=heatmap_data.columns,
                y=heatmap_data.index,
                colorscale="Blues",
                showscale=True,
                colorbar=dict(title="Average ARR ($)"),
            )
        )

        # Add text annotations
        for i, row in enumerate(heatmap_data.index):
            for j, col in enumerate(heatmap_data.columns):
                value = heatmap_data.iloc[i, j]
                if value > 0:
                    fig.add_annotation(
                        x=j,
                        y=i,
                        text=f"${value:,.0f}",
                        showarrow=False,
                        font=dict(
                            color=(
                                "white"
                                if value > heatmap_data.values.max() / 2
                                else "black"
                            )
                        ),
                    )

        fig.update_layout(
            title="Average ARR by Industry and Company Size",
            xaxis_title="Company Size",
            yaxis_title="Industry",
            height=600,
        )

        return fig

    def create_engagement_quality_analysis(
        self, enriched_accounts: pd.DataFrame
    ) -> go.Figure:
        """
        Create comprehensive engagement quality visualization

        Args:
            enriched_accounts: Enriched account dataset

        Returns:
            Plotly figure with multiple subplots
        """
        logger.info("Creating engagement quality analysis...")

        # Filter to companies with outbound activity
        engaged_companies = enriched_accounts[
            enriched_accounts["has_outbound_activity"] 
        ].copy()

        fig = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=(
                "Open Rate Distribution",
                "Click Rate vs Reply Rate",
                "Engagement Score vs ARR",
                "Campaign Volume Impact",
            ),
            specs=[
                [{"secondary_y": False}, {"secondary_y": False}],
                [{"secondary_y": False}, {"secondary_y": False}],
            ],
        )

        # 1. Open rate distribution
        fig.add_trace(
            go.Histogram(
                x=engaged_companies["open_rate"],
                nbinsx=20,
                name="Open Rate Distribution",
                marker_color="#1f77b4",
            ),
            row=1,
            col=1,
        )

        # 2. Click rate vs Reply rate scatter
        fig.add_trace(
            go.Scatter(
                x=engaged_companies["click_rate"],
                y=engaged_companies["reply_rate"],
                mode="markers",
                name="Click vs Reply Rate",
                marker=dict(
                    size=engaged_companies["total_emails_sent"] / 10,
                    color=engaged_companies["arr"],
                    colorscale="Viridis",
                    showscale=True,
                    colorbar=dict(title="ARR ($)"),
                ),
            ),
            row=1,
            col=2,
        )

        # 3. Engagement Score vs ARR
        fig.add_trace(
            go.Scatter(
                x=engaged_companies["engagement_score"],
                y=engaged_companies["arr"],
                mode="markers",
                name="Engagement vs ARR",
                marker=dict(size=8, color="#2ca02c"),
            ),
            row=2,
            col=1,
        )

        # 4. Campaign volume impact
        volume_bins = pd.cut(engaged_companies["total_emails_sent"], bins=5)
        volume_arr = engaged_companies.groupby(volume_bins)["arr"].mean()

        fig.add_trace(
            go.Bar(
                x=[str(interval) for interval in volume_arr.index],
                y=volume_arr.values,
                name="ARR by Email Volume",
                marker_color="#ff7f0e",
            ),
            row=2,
            col=2,
        )

        fig.update_layout(
            title="Engagement Quality Analysis", height=800, showlegend=False
        )

        return fig

    def create_roi_analysis_dashboard(self, roi_results: Dict) -> go.Figure:
        """
        Create comprehensive ROI analysis dashboard

        Args:
            roi_results: ROI analysis results

        Returns:
            Plotly dashboard figure
        """
        logger.info("Creating ROI analysis dashboard...")

        fig = make_subplots(
            rows=2,
            cols=3,
            subplot_titles=(
                "Overall ROI Metrics",
                "LTV:CAC Ratio",
                "ROI by Industry",
                "ROI by Company Size",
                "Cost vs Revenue",
                "Acquisition Metrics",
            ),
            specs=[
                [
                    {"secondary_y": False},
                    {"secondary_y": False},
                    {"secondary_y": False},
                ],
                [
                    {"secondary_y": False},
                    {"secondary_y": False},
                    {"secondary_y": False},
                ],
            ],
        )

        overall_metrics = roi_results.get("overall_metrics", {})
        acquisition_metrics = roi_results.get("acquisition_metrics", {})
        segment_roi = roi_results.get("segment_roi", {})

        # 1. Overall ROI Bar Chart
        roi_pct = overall_metrics.get("overall_roi", 0) * 100
        roi_color = "green" if roi_pct > 100 else "orange" if roi_pct > 0 else "red"

        fig.add_trace(
            go.Bar(
                x=["ROI"],
                y=[roi_pct],
                name="ROI (%)",
                marker_color=roi_color,
                text=[f"{roi_pct:.1f}%"],
                textposition="auto",
            ),
            row=1,
            col=1,
        )

        # Add break-even reference line
        fig.add_hline(
            y=100,
            line=dict(color="red", dash="dash"),
            annotation_text="Break-even",
            row=1,
            col=1,
        )

        # 2. LTV:CAC Ratio Bar Chart
        ltv_cac = acquisition_metrics.get("ltv_cac_ratio", 0)
        ltv_cac_color = "green" if ltv_cac > 3 else "orange" if ltv_cac > 1 else "red"

        fig.add_trace(
            go.Bar(
                x=["LTV:CAC"],
                y=[ltv_cac],
                name="LTV:CAC Ratio",
                marker_color=ltv_cac_color,
                text=[f"{ltv_cac:.1f}x"],
                textposition="auto",
            ),
            row=1,
            col=2,
        )

        # Add healthy ratio reference line
        fig.add_hline(
            y=3,
            line=dict(color="green", dash="dash"),
            annotation_text="Healthy (3x+)",
            row=1,
            col=2,
        )

        # 3. ROI by Industry
        if "industry_normalized" in segment_roi:
            industries = list(segment_roi["industry_normalized"].keys())
            industry_rois = [
                segment_roi["industry_normalized"][ind]["roi"] * 100
                for ind in industries
            ]

            fig.add_trace(
                go.Bar(
                    x=industries,
                    y=industry_rois,
                    name="Industry ROI",
                    marker_color="#2ca02c",
                ),
                row=1,
                col=3,
            )

        # 4. ROI by Company Size
        if "company_size" in segment_roi:
            sizes = list(segment_roi["company_size"].keys())
            size_rois = [
                segment_roi["company_size"][size]["roi"] * 100 for size in sizes
            ]

            fig.add_trace(
                go.Bar(x=sizes, y=size_rois, name="Size ROI", marker_color="#ff7f0e"),
                row=2,
                col=1,
            )

        # 5. Cost vs Revenue
        total_cost = overall_metrics.get("total_campaign_cost", 0)
        total_revenue = overall_metrics.get("total_attributed_arr", 0)

        fig.add_trace(
            go.Bar(
                x=["Cost", "Revenue"],
                y=[total_cost, total_revenue],
                name="Cost vs Revenue",
                marker_color=["red", "green"],
            ),
            row=2,
            col=2,
        )

        # 6. Acquisition Metrics Summary
        metrics_text = f"""
        Companies Engaged: {acquisition_metrics.get('companies_engaged', 0)}
        CAC: ${acquisition_metrics.get('customer_acquisition_cost', 0):,.0f}
        Avg LTV: ${acquisition_metrics.get('average_ltv', 0):,.0f}
        """

        fig.add_trace(
            go.Scatter(
                x=[0.5],
                y=[0.5],
                mode="text",
                text=metrics_text,
                textfont=dict(size=12),
                showlegend=False,
            ),
            row=2,
            col=3,
        )

        fig.update_layout(title="ROI Analysis Dashboard", height=800, showlegend=False)

        return fig

    def create_time_series_analysis(self, matched_outbound: pd.DataFrame) -> go.Figure:
        """
        Create time series analysis of outbound campaign performance

        Args:
            matched_outbound: Matched outbound dataset

        Returns:
            Plotly time series figure
        """
        logger.info("Creating time series analysis...")

        # Ensure send_date is datetime
        matched_outbound = matched_outbound.copy()
        matched_outbound["send_date"] = pd.to_datetime(matched_outbound["send_date"])

        # Aggregate by week
        weekly_data = (
            matched_outbound.set_index("send_date")
            .resample("W")
            .agg(
                {"email": "count", "opened": "sum", "clicked": "sum", "replied": "sum"}
            )
            .reset_index()
        )

        # Calculate rates
        weekly_data["open_rate"] = weekly_data["opened"] / weekly_data["email"]
        weekly_data["click_rate"] = weekly_data["clicked"] / weekly_data["email"]
        weekly_data["reply_rate"] = weekly_data["replied"] / weekly_data["email"]

        fig = make_subplots(
            rows=2,
            cols=1,
            subplot_titles=("Email Volume Over Time", "Engagement Rates Over Time"),
            shared_xaxes=True,
        )

        # Volume chart
        fig.add_trace(
            go.Scatter(
                x=weekly_data["send_date"],
                y=weekly_data["email"],
                mode="lines+markers",
                name="Emails Sent",
                line=dict(color="#1f77b4", width=2),
            ),
            row=1,
            col=1,
        )

        # Engagement rates
        fig.add_trace(
            go.Scatter(
                x=weekly_data["send_date"],
                y=weekly_data["open_rate"],
                mode="lines",
                name="Open Rate",
                line=dict(color="#2ca02c"),
            ),
            row=2,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=weekly_data["send_date"],
                y=weekly_data["click_rate"],
                mode="lines",
                name="Click Rate",
                line=dict(color="#ff7f0e"),
            ),
            row=2,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=weekly_data["send_date"],
                y=weekly_data["reply_rate"],
                mode="lines",
                name="Reply Rate",
                line=dict(color="#d62728"),
            ),
            row=2,
            col=1,
        )

        fig.update_layout(
            title="Outbound Campaign Performance Over Time",
            height=600,
            xaxis_title="Date",
        )

        return fig

    def create_actionable_insights_summary(self, analysis_results: Dict) -> go.Figure:
        """
        Create visual summary of actionable insights for GTM team

        Args:
            analysis_results: Complete analysis results

        Returns:
            Plotly figure with insights summary
        """
        logger.info("Creating actionable insights summary...")

        # Extract insights from all analyses
        all_insights = []

        if "outbound_comparison" in analysis_results:
            all_insights.extend(
                analysis_results["outbound_comparison"].get("summary_insights", [])
            )

        if "engagement_quality" in analysis_results:
            all_insights.extend(
                analysis_results["engagement_quality"].get("insights", [])
            )

        if "roi_analysis" in analysis_results:
            all_insights.extend(analysis_results["roi_analysis"].get("insights", []))

        if "executive_summary" in analysis_results:
            all_insights.extend(
                analysis_results["executive_summary"].get("recommendations", [])
            )

        # Create insights visualization
        fig = go.Figure()

        # Create a text-based insights display
        insights_text = "<br><br>".join(
            [f"• {insight}" for insight in all_insights[:10]]
        )  # Top 10 insights

        fig.add_trace(
            go.Scatter(
                x=[0.5],
                y=[0.5],
                mode="text",
                text=f"<b>KEY ACTIONABLE INSIGHTS:</b><br><br>{insights_text}",
                textfont=dict(size=14),
                showlegend=False,
            )
        )

        fig.update_layout(
            title="Actionable Insights for GTM Team",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            height=600,
            margin=dict(l=50, r=50, t=100, b=50),
        )

        return fig

    def save_all_visualizations(
        self, analysis_results: Dict, output_dir: str = "visualizations/"
    ):
        """
        Generate and save all visualizations for the analysis

        Args:
            analysis_results: Complete analysis results
            output_dir: Directory to save visualizations
        """
        import os

        os.makedirs(output_dir, exist_ok=True)

        logger.info(f"Saving all visualizations to {output_dir}")

        try:
            # Load data for visualizations that need it
            from data_cleaning import DataCleaner

            cleaner = DataCleaner()
            enriched_accounts = pd.read_csv("data/processed/accounts_cleaned.csv")
            matched_outbound = pd.read_csv("data/processed/outbound_matched.csv")

            # Generate and save each visualization
            visualizations = [
                (
                    "arr_impact_summary",
                    self.create_arr_impact_summary(analysis_results),
                ),
                ("conversion_funnel", self.create_conversion_funnel(matched_outbound)),
                (
                    "segment_heatmap",
                    self.create_segment_performance_heatmap(enriched_accounts),
                ),
                (
                    "engagement_analysis",
                    self.create_engagement_quality_analysis(enriched_accounts),
                ),
                (
                    "roi_dashboard",
                    self.create_roi_analysis_dashboard(
                        analysis_results.get("roi_analysis", {})
                    ),
                ),
                ("time_series", self.create_time_series_analysis(matched_outbound)),
                (
                    "insights_summary",
                    self.create_actionable_insights_summary(analysis_results),
                ),
            ]

            for name, fig in visualizations:
                # Save as HTML
                fig.write_html(f"{output_dir}/{name}.html")
                # Save as PNG (requires kaleido)
                try:
                    fig.write_image(f"{output_dir}/{name}.png", width=1200, height=800)
                except Exception as e:
                    logger.warning(f"Could not save PNG for {name}: {e}")

                logger.info(f"Saved {name} visualization")

            logger.info("All visualizations saved successfully!")

        except Exception as e:
            logger.error(f"Error saving visualizations: {e}")


def main():
    """Demo function showing visualization capabilities"""
    # This would typically be called with real analysis results
    print("GTM Visualization Suite - Demo Mode")
    print("Use with real analysis results from OutboundImpactAnalyzer")


if __name__ == "__main__":
    main()
