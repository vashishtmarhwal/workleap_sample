"""
Impact analysis module for GTM outbound campaign effectiveness
"""

import pandas as pd
import numpy as np
import os
from typing import Dict, List, Tuple, Any
from scipy import stats
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import logging
import warnings

warnings.filterwarnings("ignore")

from data_cleaning import DataCleaner
from utils import calculate_data_quality_score

logger = logging.getLogger(__name__)


class OutboundImpactAnalyzer:
    """Main class for analyzing outbound campaign impact on ARR"""

    def __init__(self):
        self.cleaner = DataCleaner()
        self.impact_results = {}

    def load_clean_data(
        self, force_refresh: bool = False
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Load and clean data, using cached versions if available

        Args:
            force_refresh: Force re-cleaning of data

        Returns:
            Tuple of (enriched_accounts, clean_outbound, matched_outbound)
        """
        try:
            if not force_refresh:
                # Try to load processed data first
                # Get project root directory (gtm-outbound-analysis)
                current_dir = os.path.dirname(
                    os.path.abspath(__file__)
                )  # src directory
                project_root = os.path.dirname(
                    current_dir
                )  # gtm-outbound-analysis directory

                enriched_accounts = pd.read_csv(
                    os.path.join(
                        project_root, "data", "processed", "accounts_cleaned.csv"
                    )
                )
                clean_outbound = pd.read_csv(
                    os.path.join(
                        project_root, "data", "processed", "outbound_cleaned.csv"
                    )
                )
                matched_outbound = pd.read_csv(
                    os.path.join(
                        project_root, "data", "processed", "outbound_matched.csv"
                    )
                )

                logger.info("Loaded processed data from cache")
                return enriched_accounts, clean_outbound, matched_outbound
        except FileNotFoundError:
            logger.info("No cached data found, running cleaning pipeline...")

        # Run full cleaning pipeline
        # Get project root directory (gtm-outbound-analysis)
        current_dir = os.path.dirname(os.path.abspath(__file__))  # src directory
        project_root = os.path.dirname(current_dir)  # gtm-outbound-analysis directory

        account_df, outbound_df = self.cleaner.load_and_profile_data(
            os.path.join(project_root, "data", "raw", "accounts.csv"),
            os.path.join(project_root, "data", "raw", "outbound.csv"),
        )

        account_clean = self.cleaner.clean_account_data(account_df)
        outbound_clean = self.cleaner.clean_outbound_data(outbound_df)
        matched_outbound = self.cleaner.match_datasets(account_clean, outbound_clean)
        enriched_accounts = self.cleaner.calculate_company_metrics(
            account_clean, matched_outbound
        )

        # Save processed data
        save_path = os.path.join(project_root, "data", "processed")
        self.cleaner.save_cleaned_data(
            enriched_accounts, outbound_clean, matched_outbound, save_path
        )

        return enriched_accounts, outbound_clean, matched_outbound

    def define_impact_methodology(self) -> Dict[str, Any]:
        """
        Define how we measure outbound impact on ARR

        Returns:
            Dictionary containing impact methodology definitions
        """
        methodology = {
            "primary_metric": "arr",
            "impact_definition": {
                "direct_correlation": "Statistical correlation between outbound engagement and ARR",
                "segment_comparison": "ARR differences between companies with/without outbound activity",
                "engagement_influence": "ARR variation by engagement quality (open/click/reply rates)",
                "temporal_impact": "ARR changes following outbound campaign launches",
            },
            "control_variables": [
                "company_size",
                "industry_normalized",
                "country",
                "signup_date",
                "deal_stage",
                "feature_event_count",
            ],
            "engagement_metrics": [
                "total_emails_sent",
                "open_rate",
                "click_rate",
                "reply_rate",
                "engagement_score",
                "campaign_count",
            ],
            "statistical_tests": [
                "correlation_analysis",
                "mann_whitney_u",
                "t_test_independent",
                "linear_regression",
                "segment_analysis",
            ],
            "significance_threshold": 0.05,
        }

        logger.info("Impact methodology defined")
        return methodology

    def perform_correlation_analysis(
        self, enriched_accounts: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Perform correlation analysis between outbound metrics and ARR

        Args:
            enriched_accounts: Enriched account dataset

        Returns:
            Correlation analysis results
        """
        logger.info("Performing correlation analysis...")

        # Select numeric columns for correlation
        numeric_cols = [
            "arr",
            "total_emails_sent",
            "open_rate",
            "click_rate",
            "reply_rate",
            "engagement_score",
            "campaign_count",
            "employee_count",
            "logins_last_30d",
            "feature_event_count",
        ]

        correlation_data = enriched_accounts[numeric_cols].copy()

        # Calculate correlations with ARR
        arr_correlations = correlation_data.corr()["arr"].sort_values(
            key=abs, ascending=False
        )

        # Statistical significance testing
        significance_results = {}
        for col in numeric_cols:
            if col != "arr":
                # Remove null values for correlation test
                x = correlation_data["arr"].dropna()
                y = correlation_data[col].dropna()

                # Find common indices
                common_idx = x.index.intersection(y.index)
                if len(common_idx) > 10:  # Minimum sample size
                    corr_coef, p_value = stats.pearsonr(x[common_idx], y[common_idx])
                    significance_results[col] = {
                        "correlation": corr_coef,
                        "p_value": p_value,
                        "significant": p_value < 0.05,
                        "sample_size": len(common_idx),
                    }

        results = {
            "correlation_matrix": correlation_data.corr(),
            "arr_correlations": arr_correlations,
            "significance_tests": significance_results,
            "strongest_positive_correlation": (
                arr_correlations[arr_correlations > 0].index[1]
                if len(arr_correlations[arr_correlations > 0]) > 1
                else None
            ),
            "strongest_negative_correlation": (
                arr_correlations[arr_correlations < 0].index[0]
                if len(arr_correlations[arr_correlations < 0]) > 0
                else None
            ),
        }

        logger.info(
            f"Correlation analysis complete. Strongest ARR correlation: {arr_correlations.iloc[1]:.3f}"
        )
        return results

    def analyze_outbound_vs_no_outbound(
        self, enriched_accounts: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Compare companies with outbound activity vs. those without

        Args:
            enriched_accounts: Enriched account dataset

        Returns:
            Comparative analysis results
        """
        logger.info("Analyzing outbound vs. no-outbound companies...")

        # Split companies by outbound activity
        with_outbound = enriched_accounts[
            enriched_accounts["has_outbound_activity"] 
        ].copy()
        without_outbound = enriched_accounts[
            enriched_accounts["has_outbound_activity"]  is False
        ].copy()

        logger.info(f"Companies with outbound: {len(with_outbound)}")
        logger.info(f"Companies without outbound: {len(without_outbound)}")

        if len(without_outbound) == 0:
            logger.warning("No companies without outbound activity found")
            return {"warning": "All companies have outbound activity"}

        # Statistical comparison
        comparison_metrics = [
            "arr",
            "employee_count",
            "logins_last_30d",
            "feature_event_count",
        ]
        statistical_tests = {}

        for metric in comparison_metrics:
            group1 = with_outbound[metric].dropna()
            group2 = without_outbound[metric].dropna()

            if len(group1) > 0 and len(group2) > 0:
                # Mann-Whitney U test (non-parametric)
                statistic, p_value = stats.mannwhitneyu(
                    group1, group2, alternative="two-sided"
                )

                # T-test for comparison
                t_stat, t_p_value = stats.ttest_ind(group1, group2, equal_var=False)

                statistical_tests[metric] = {
                    "with_outbound_mean": group1.mean(),
                    "without_outbound_mean": group2.mean(),
                    "with_outbound_median": group1.median(),
                    "without_outbound_median": group2.median(),
                    "mann_whitney_p": p_value,
                    "ttest_p": t_p_value,
                    "significant": p_value < 0.05,
                    "effect_size": (group1.mean() - group2.mean())
                    / np.sqrt((group1.var() + group2.var()) / 2),
                    "sample_sizes": (len(group1), len(group2)),
                }

        # Segment analysis
        segment_analysis = self._analyze_segments_by_outbound(
            with_outbound, without_outbound
        )

        results = {
            "sample_sizes": {
                "with_outbound": len(with_outbound),
                "without_outbound": len(without_outbound),
            },
            "statistical_tests": statistical_tests,
            "segment_analysis": segment_analysis,
            "summary_insights": self._generate_comparison_insights(statistical_tests),
        }

        return results

    def _analyze_segments_by_outbound(
        self, with_outbound: pd.DataFrame, without_outbound: pd.DataFrame
    ) -> Dict[str, Any]:
        """Analyze impact by industry and company size segments"""
        segment_results = {}

        # Industry analysis
        industry_comparison = {}
        for industry in with_outbound["industry_normalized"].unique():
            with_industry = with_outbound[
                with_outbound["industry_normalized"] == industry
            ]["arr"]
            without_industry = without_outbound[
                without_outbound["industry_normalized"] == industry
            ]["arr"]

            if len(with_industry) > 0 and len(without_industry) > 0:
                industry_comparison[industry] = {
                    "with_outbound_mean_arr": with_industry.mean(),
                    "without_outbound_mean_arr": without_industry.mean(),
                    "arr_difference": with_industry.mean() - without_industry.mean(),
                    "sample_sizes": (len(with_industry), len(without_industry)),
                }

        segment_results["by_industry"] = industry_comparison

        # Company size analysis
        size_comparison = {}
        for size in with_outbound["company_size"].unique():
            with_size = with_outbound[with_outbound["company_size"] == size]["arr"]
            without_size = without_outbound[without_outbound["company_size"] == size][
                "arr"
            ]

            if len(with_size) > 0 and len(without_size) > 0:
                size_comparison[size] = {
                    "with_outbound_mean_arr": with_size.mean(),
                    "without_outbound_mean_arr": without_size.mean(),
                    "arr_difference": with_size.mean() - without_size.mean(),
                    "sample_sizes": (len(with_size), len(without_size)),
                }

        segment_results["by_company_size"] = size_comparison

        return segment_results

    def _generate_comparison_insights(self, statistical_tests: Dict) -> List[str]:
        """Generate actionable insights from statistical comparisons"""
        insights = []

        if "arr" in statistical_tests:
            arr_data = statistical_tests["arr"]
            if arr_data["significant"]:
                diff = (
                    arr_data["with_outbound_mean"] - arr_data["without_outbound_mean"]
                )
                insights.append(
                    f"Companies with outbound activity have statistically significant {'higher' if diff > 0 else 'lower'} ARR (${diff:,.0f} difference)"
                )
            else:
                insights.append(
                    "No statistically significant ARR difference between companies with/without outbound activity"
                )

        # Effect size interpretation
        for metric, data in statistical_tests.items():
            effect_size = abs(data.get("effect_size", 0))
            if effect_size > 0.8:
                insights.append(
                    f"Large effect size detected for {metric} (Cohen's d = {effect_size:.2f})"
                )
            elif effect_size > 0.5:
                insights.append(
                    f"Medium effect size detected for {metric} (Cohen's d = {effect_size:.2f})"
                )

        return insights

    def analyze_engagement_quality_impact(
        self, enriched_accounts: pd.DataFrame
    ) -> Dict[str, Any]:
        """
        Analyze how engagement quality affects ARR

        Args:
            enriched_accounts: Enriched account dataset with engagement metrics

        Returns:
            Engagement quality analysis results
        """
        logger.info("Analyzing engagement quality impact...")

        # Filter to companies with outbound activity
        engaged_companies = enriched_accounts[
            enriched_accounts["has_outbound_activity"] 
        ].copy()

        if len(engaged_companies) == 0:
            return {"error": "No companies with outbound engagement found"}

        # Create engagement quality buckets
        engaged_companies["engagement_bucket"] = pd.cut(
            engaged_companies["engagement_score"],
            bins=4,
            labels=["Low", "Medium-Low", "Medium-High", "High"],
        )

        # Analyze ARR by engagement quality
        engagement_analysis = {}
        for bucket in ["Low", "Medium-Low", "Medium-High", "High"]:
            bucket_data = engaged_companies[
                engaged_companies["engagement_bucket"] == bucket
            ]
            if len(bucket_data) > 0:
                engagement_analysis[bucket] = {
                    "count": len(bucket_data),
                    "mean_arr": bucket_data["arr"].mean(),
                    "median_arr": bucket_data["arr"].median(),
                    "std_arr": bucket_data["arr"].std(),
                    "mean_engagement_score": bucket_data["engagement_score"].mean(),
                }

        # Regression analysis: engagement metrics vs ARR
        engagement_features = [
            "open_rate",
            "click_rate",
            "reply_rate",
            "total_emails_sent",
        ]
        X = engaged_companies[engagement_features].fillna(0)
        y = engaged_companies["arr"].fillna(0)

        # Remove zero ARR for meaningful analysis
        mask = y > 0
        X_filtered = X[mask]
        y_filtered = y[mask]

        regression_results = {}
        if len(X_filtered) > 10:  # Minimum sample size
            X_train, X_test, y_train, y_test = train_test_split(
                X_filtered, y_filtered, test_size=0.2, random_state=42
            )

            model = LinearRegression()
            model.fit(X_train, y_train)

            y_pred = model.predict(X_test)
            r2 = r2_score(y_test, y_pred)

            regression_results = {
                "r2_score": r2,
                "coefficients": dict(zip(engagement_features, model.coef_)),
                "intercept": model.intercept_,
                "feature_importance": dict(
                    zip(engagement_features, abs(model.coef_) / sum(abs(model.coef_)))
                ),
                "sample_size": len(X_filtered),
            }

        results = {
            "engagement_bucket_analysis": engagement_analysis,
            "regression_analysis": regression_results,
            "insights": self._generate_engagement_insights(
                engagement_analysis, regression_results
            ),
        }

        return results

    def _generate_engagement_insights(
        self, bucket_analysis: Dict, regression_analysis: Dict
    ) -> List[str]:
        """Generate insights from engagement quality analysis"""
        insights = []

        if bucket_analysis:
            # Find highest performing engagement bucket
            bucket_arrs = {
                bucket: data["mean_arr"] for bucket, data in bucket_analysis.items()
            }
            best_bucket = max(bucket_arrs, key=bucket_arrs.get)
            worst_bucket = min(bucket_arrs, key=bucket_arrs.get)

            insights.append(
                f"'{best_bucket}' engagement companies have highest average ARR (${bucket_arrs[best_bucket]:,.0f})"
            )

            arr_diff = bucket_arrs[best_bucket] - bucket_arrs[worst_bucket]
            insights.append(
                f"ARR difference between highest and lowest engagement: ${arr_diff:,.0f}"
            )

        if regression_analysis and regression_analysis.get("r2_score", 0) > 0.1:
            r2 = regression_analysis["r2_score"]
            insights.append(f"Engagement metrics explain {r2*100:.1f}% of ARR variance")

            # Most important feature
            importance = regression_analysis.get("feature_importance", {})
            if importance:
                most_important = max(importance, key=importance.get)
                insights.append(
                    f"'{most_important}' is the strongest predictor of ARR among engagement metrics"
                )

        return insights

    def calculate_roi_metrics(
        self, enriched_accounts: pd.DataFrame, cost_per_email: float = 2.0
    ) -> Dict[str, Any]:
        """
        Calculate ROI and business metrics for outbound campaigns

        Args:
            enriched_accounts: Enriched account dataset
            cost_per_email: Estimated cost per email sent

        Returns:
            ROI analysis results
        """
        logger.info("Calculating ROI metrics...")

        # Filter to companies with outbound activity
        outbound_companies = enriched_accounts[
            enriched_accounts["has_outbound_activity"] 
        ].copy()

        if len(outbound_companies) == 0:
            return {"error": "No companies with outbound activity for ROI calculation"}

        # Calculate campaign costs
        outbound_companies["campaign_cost"] = (
            outbound_companies["total_emails_sent"] * cost_per_email
        )

        # ROI calculations
        total_emails_sent = outbound_companies["total_emails_sent"].sum()
        total_campaign_cost = total_emails_sent * cost_per_email
        total_arr_from_outbound_companies = outbound_companies["arr"].sum()

        # Attribution methodology: assume % of ARR attributable to outbound
        # Conservative estimate: engagement_score as attribution factor
        outbound_companies["arr_attribution_factor"] = np.minimum(
            outbound_companies["engagement_score"] * 2,  # Scale engagement score
            0.3,  # Cap at 30% attribution
        )

        outbound_companies["attributed_arr"] = (
            outbound_companies["arr"] * outbound_companies["arr_attribution_factor"]
        )

        total_attributed_arr = outbound_companies["attributed_arr"].sum()

        # ROI calculations
        overall_roi = (
            (total_attributed_arr - total_campaign_cost) / total_campaign_cost
            if total_campaign_cost > 0
            else 0
        )
        roi_multiple = (
            total_attributed_arr / total_campaign_cost if total_campaign_cost > 0 else 0
        )

        # Customer acquisition cost (CAC) and lifetime value (LTV)
        companies_with_replies = len(
            outbound_companies[outbound_companies["total_replies"] > 0]
        )
        cac = (
            total_campaign_cost / companies_with_replies
            if companies_with_replies > 0
            else 0
        )
        avg_ltv = outbound_companies[outbound_companies["total_replies"] > 0][
            "attributed_arr"
        ].mean()
        ltv_cac_ratio = avg_ltv / cac if cac > 0 else 0

        # Segment ROI analysis
        segment_roi = {}
        for segment in ["industry_normalized", "company_size"]:
            segment_roi[segment] = {}
            for segment_value in outbound_companies[segment].unique():
                segment_data = outbound_companies[
                    outbound_companies[segment] == segment_value
                ]
                segment_cost = segment_data["campaign_cost"].sum()
                segment_arr = segment_data["attributed_arr"].sum()

                if segment_cost > 0:
                    segment_roi[segment][segment_value] = {
                        "roi": (segment_arr - segment_cost) / segment_cost,
                        "attributed_arr": segment_arr,
                        "cost": segment_cost,
                        "companies": len(segment_data),
                    }

        results = {
            "overall_metrics": {
                "total_emails_sent": total_emails_sent,
                "total_campaign_cost": total_campaign_cost,
                "total_attributed_arr": total_attributed_arr,
                "overall_roi": overall_roi,
                "roi_multiple": roi_multiple,
            },
            "acquisition_metrics": {
                "companies_engaged": companies_with_replies,
                "customer_acquisition_cost": cac,
                "average_ltv": avg_ltv,
                "ltv_cac_ratio": ltv_cac_ratio,
            },
            "segment_roi": segment_roi,
            "insights": self._generate_roi_insights(
                overall_roi, ltv_cac_ratio, segment_roi
            ),
        }

        logger.info(f"ROI analysis complete. Overall ROI: {overall_roi*100:.1f}%")
        return results

    def _generate_roi_insights(
        self, overall_roi: float, ltv_cac_ratio: float, segment_roi: Dict
    ) -> List[str]:
        """Generate ROI insights for GTM team"""
        insights = []

        # Overall ROI insights
        if overall_roi > 2.0:  # 200% ROI
            insights.append(
                f"Excellent ROI: Outbound campaigns generating {overall_roi*100:.0f}% return"
            )
        elif overall_roi > 1.0:  # 100% ROI
            insights.append(
                f"Positive ROI: Outbound campaigns generating {overall_roi*100:.0f}% return"
            )
        elif overall_roi > 0:
            insights.append(
                f"Marginal ROI: Outbound campaigns generating {overall_roi*100:.0f}% return - consider optimization"
            )
        else:
            insights.append(
                "Negative ROI: Outbound campaigns not yet profitable - requires strategy review"
            )

        # LTV:CAC insights
        if ltv_cac_ratio > 3:
            insights.append(
                f"Strong unit economics: LTV:CAC ratio of {ltv_cac_ratio:.1f}x"
            )
        elif ltv_cac_ratio > 1:
            insights.append(
                f"Positive unit economics: LTV:CAC ratio of {ltv_cac_ratio:.1f}x"
            )
        else:
            insights.append("Concerning unit economics: LTV:CAC ratio below 1x")

        # Best performing segments
        if "industry_normalized" in segment_roi:
            industry_rois = {
                k: v["roi"] for k, v in segment_roi["industry_normalized"].items()
            }
            if industry_rois:
                best_industry = max(industry_rois, key=industry_rois.get)
                insights.append(
                    f"Top performing industry: {best_industry} ({industry_rois[best_industry]*100:.0f}% ROI)"
                )

        return insights

    def run_comprehensive_analysis(self, force_refresh: bool = False) -> Dict[str, Any]:
        """
        Run complete impact analysis pipeline

        Args:
            force_refresh: Force re-processing of data

        Returns:
            Complete analysis results
        """
        logger.info("Starting comprehensive outbound impact analysis...")

        # Load clean data
        enriched_accounts, clean_outbound, matched_outbound = self.load_clean_data(
            force_refresh
        )

        # Define methodology
        methodology = self.define_impact_methodology()

        # Run all analyses
        correlation_results = self.perform_correlation_analysis(enriched_accounts)
        comparison_results = self.analyze_outbound_vs_no_outbound(enriched_accounts)
        engagement_results = self.analyze_engagement_quality_impact(enriched_accounts)
        roi_results = self.calculate_roi_metrics(enriched_accounts)

        # Compile final results
        comprehensive_results = {
            "methodology": methodology,
            "data_overview": {
                "total_companies": len(enriched_accounts),
                "companies_with_outbound": enriched_accounts[
                    "has_outbound_activity"
                ].sum(),
                "total_outbound_records": len(matched_outbound),
                "outbound_coverage_rate": enriched_accounts[
                    "has_outbound_activity"
                ].mean(),
            },
            "correlation_analysis": correlation_results,
            "outbound_comparison": comparison_results,
            "engagement_quality": engagement_results,
            "roi_analysis": roi_results,
            "executive_summary": self._generate_executive_summary(
                correlation_results, comparison_results, engagement_results, roi_results
            ),
        }

        # Cache results
        self.impact_results = comprehensive_results

        logger.info("Comprehensive analysis complete!")
        return comprehensive_results

    def _generate_executive_summary(
        self,
        correlation_results: Dict,
        comparison_results: Dict,
        engagement_results: Dict,
        roi_results: Dict,
    ) -> Dict[str, Any]:
        """Generate executive summary for GTM leadership"""
        summary = {"key_findings": [], "recommendations": [], "metrics_snapshot": {}}

        # Key findings
        if "arr_correlations" in correlation_results:
            strongest_corr = correlation_results["arr_correlations"].iloc[
                1
            ]  # Second item (first is ARR itself)
            summary["key_findings"].append(
                f"Strongest outbound-ARR correlation: {strongest_corr:.3f}"
            )

        if (
            "statistical_tests" in comparison_results
            and "arr" in comparison_results["statistical_tests"]
        ):
            arr_test = comparison_results["statistical_tests"]["arr"]
            if arr_test["significant"]:
                diff = (
                    arr_test["with_outbound_mean"] - arr_test["without_outbound_mean"]
                )
                summary["key_findings"].append(
                    f"Companies with outbound show ${diff:,.0f} higher average ARR"
                )

        if "overall_metrics" in roi_results:
            roi = roi_results["overall_metrics"]["overall_roi"]
            summary["key_findings"].append(f"Overall outbound ROI: {roi*100:.1f}%")

        # Recommendations
        summary["recommendations"].extend(
            [
                "Focus outbound efforts on highest-engagement segments",
                "Optimize campaigns for reply generation over volume",
                "Implement attribution tracking for more precise ROI measurement",
                "A/B test messaging across different industry segments",
            ]
        )

        # Metrics snapshot
        if roi_results and "overall_metrics" in roi_results:
            summary["metrics_snapshot"] = {
                "total_attributed_arr": roi_results["overall_metrics"][
                    "total_attributed_arr"
                ],
                "campaign_roi": roi_results["overall_metrics"]["overall_roi"],
                "ltv_cac_ratio": roi_results.get("acquisition_metrics", {}).get(
                    "ltv_cac_ratio", 0
                ),
            }

        return summary


def main():
    """Main execution function for impact analysis"""
    analyzer = OutboundImpactAnalyzer()
    results = analyzer.run_comprehensive_analysis()

    # Print executive summary
    print("\n" + "=" * 50)
    print("OUTBOUND IMPACT ANALYSIS - EXECUTIVE SUMMARY")
    print("=" * 50)

    exec_summary = results["executive_summary"]

    print("\nKEY FINDINGS:")
    for finding in exec_summary["key_findings"]:
        print(f"• {finding}")

    print("\nRECOMMENDATIONS:")
    for rec in exec_summary["recommendations"]:
        print(f"• {rec}")

    if exec_summary["metrics_snapshot"]:
        print(f"\nMETRICS SNAPSHOT:")
        metrics = exec_summary["metrics_snapshot"]
        for key, value in metrics.items():
            if isinstance(value, float):
                if "ratio" in key or "roi" in key:
                    print(f"• {key}: {value:.2f}")
                else:
                    print(f"• {key}: ${value:,.0f}")
            else:
                print(f"• {key}: {value}")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()
