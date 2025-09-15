"""
Data cleaning and normalization module for GTM outbound analysis
"""

import pandas as pd
from typing import Dict, Tuple
from fuzzywuzzy import fuzz, process
import pycountry
import logging
from pathlib import Path

from utils import (
    profile_dataframe,
    standardize_domain,
    extract_domain_from_email,
    validate_required_columns,
    safe_numeric_conversion,
    calculate_data_quality_score,
)

logger = logging.getLogger(__name__)


class DataCleaner:
    """Main class for data cleaning and normalization operations"""

    def __init__(self):
        self.industry_mapping = self._create_industry_mapping()
        self.country_mapping = self._create_country_mapping()

    def _create_industry_mapping(self) -> Dict[str, str]:
        """Create mapping for industry normalization"""
        return {
            # Technology
            "technology": "Technology",
            "tech": "Technology",
            "software": "Technology",
            "saas": "Technology",
            "it": "Technology",
            "information technology": "Technology",
            "computer": "Technology",
            "internet": "Technology",
            "telecommunications": "Technology",
            "fintech": "Technology",
            # Healthcare
            "healthcare": "Healthcare",
            "health": "Healthcare",
            "medical": "Healthcare",
            "pharmaceutical": "Healthcare",
            "pharma": "Healthcare",
            "biotechnology": "Healthcare",
            "biotech": "Healthcare",
            # Finance
            "finance": "Finance",
            "financial": "Finance",
            "banking": "Finance",
            "insurance": "Finance",
            "investment": "Finance",
            "accounting": "Finance",
            # Manufacturing
            "manufacturing": "Manufacturing",
            "industrial": "Manufacturing",
            "automotive": "Manufacturing",
            "construction": "Manufacturing",
            "engineering": "Manufacturing",
            # Healthcare (additional mappings)
            "medical device": "Healthcare",
            "medical devices": "Healthcare",
            # Professional Services
            "consulting": "Professional Services",
            "legal": "Professional Services",
            "professional services": "Professional Services",
            "marketing": "Professional Services",
            "advertising": "Professional Services",
            "public relations": "Professional Services",
            # Finance (additional mappings)
            "financial services": "Finance",
            "financial planning": "Finance",
            # Technology (additional mappings)
            "software development": "Technology",
            # Retail
            "retail": "Retail",
            "e-commerce": "Retail",
            "ecommerce": "Retail",
            "consumer goods": "Retail",
            "fashion": "Retail",
            "food": "Retail",
            "hospitality": "Retail",
        }

    def _create_country_mapping(self) -> Dict[str, str]:
        """Create mapping for country normalization using pycountry"""
        mapping = {}

        for country in pycountry.countries:
            # Add official name
            mapping[country.name.lower()] = country.name

            # Add common name if different
            if hasattr(country, "common_name"):
                mapping[country.common_name.lower()] = country.name

            # Add alpha-2 and alpha-3 codes
            mapping[country.alpha_2.lower()] = country.name
            mapping[country.alpha_3.lower()] = country.name

        # Add common variations
        common_variations = {
            "usa": "United States",
            "us": "United States",
            "america": "United States",
            "uk": "United Kingdom",
            "britain": "United Kingdom",
            "england": "United Kingdom",
        }
        mapping.update(common_variations)

        return mapping

    def load_and_profile_data(
        self, account_path: str, outbound_path: str
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Load datasets and generate initial profiles

        Args:
            account_path: Path to account dataset CSV
            outbound_path: Path to outbound dataset CSV

        Returns:
            Tuple of (account_df, outbound_df)
        """
        logger.info("Loading datasets...")

        # Load datasets
        account_df = pd.read_csv(account_path)
        outbound_df = pd.read_csv(outbound_path)

        # Validate required columns
        account_required = [
            "company_name",
            "domain",
            "employee_count",
            "location",
            "industry",
            "logins_last_30d",
            "contacts in account",
            "feature_event_count",
            "deal_stage",
            "arr",
            "signup_date",
        ]

        outbound_required = [
            "email",
            "name",
            "company_domain",
            "outbound_campaign_id",
            "send_date",
            "opened",
            "clicked",
            "replied",
        ]

        validate_required_columns(account_df, account_required, "Account dataset")
        validate_required_columns(outbound_df, outbound_required, "Outbound dataset")

        # Generate profiles
        account_profile = profile_dataframe(account_df, "Account Dataset")
        outbound_profile = profile_dataframe(outbound_df, "Outbound Dataset")

        logger.info(
            f"Account data quality score: {calculate_data_quality_score(account_df):.3f}"
        )
        logger.info(
            f"Outbound data quality score: {calculate_data_quality_score(outbound_df):.3f}"
        )

        return account_df, outbound_df

    def normalize_industry(self, industry: str) -> str:
        """
        Normalize industry to standard buckets

        Args:
            industry: Raw industry string

        Returns:
            Normalized industry category
        """
        if pd.isna(industry) or industry == "":
            return "Other"

        industry_clean = str(industry).lower().strip()

        # Direct mapping
        if industry_clean in self.industry_mapping:
            return self.industry_mapping[industry_clean]

        # Fuzzy matching for partial matches
        best_match = process.extractOne(
            industry_clean,
            self.industry_mapping.keys(),
            scorer=fuzz.token_sort_ratio,
            score_cutoff=70,
        )

        if best_match:
            return self.industry_mapping[best_match[0]]

        return "Other"

    def normalize_company_size(self, employee_count) -> str:
        """
        Normalize employee count to size buckets

        Args:
            employee_count: Number of employees (can be string or numeric)

        Returns:
            Company size category
        """
        if pd.isna(employee_count):
            return "Unknown"

        try:
            employee_count = int(float(employee_count))
            if employee_count <= 0:
                return "Unknown"
        except (ValueError, TypeError):
            return "Unknown"

        if employee_count <= 50:
            return "Small (1-50)"
        elif employee_count <= 250:
            return "Medium (51-250)"
        elif employee_count <= 1000:
            return "Large (251-1000)"
        else:
            return "Enterprise (1000+)"

    def normalize_location(self, location: str) -> str:
        """
        Normalize location to country level

        Args:
            location: Raw location string

        Returns:
            Normalized country name
        """
        if pd.isna(location) or location == "":
            return "Unknown"

        location_clean = str(location).lower().strip()

        # Direct mapping
        if location_clean in self.country_mapping:
            return self.country_mapping[location_clean]

        # Extract country from "City, Country" format
        if "," in location_clean:
            country_part = location_clean.split(",")[-1].strip()
            if country_part in self.country_mapping:
                return self.country_mapping[country_part]

        # Fuzzy matching
        best_match = process.extractOne(
            location_clean,
            self.country_mapping.keys(),
            scorer=fuzz.token_sort_ratio,
            score_cutoff=80,
        )

        if best_match:
            return self.country_mapping[best_match[0]]

        return "Other"

    def clean_account_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and normalize account dataset

        Args:
            df: Raw account DataFrame

        Returns:
            Cleaned account DataFrame
        """
        logger.info("Cleaning account dataset...")
        cleaned_df = df.copy()

        # Normalize column names (handle spaces in column names)
        cleaned_df = cleaned_df.rename(
            columns={"contacts in account": "contacts_in_account"}
        )

        # Standardize domains
        cleaned_df["domain_clean"] = cleaned_df["domain"].apply(standardize_domain)

        # Normalize categorical fields
        cleaned_df["industry_normalized"] = cleaned_df["industry"].apply(
            self.normalize_industry
        )
        cleaned_df["company_size"] = cleaned_df["employee_count"].apply(
            self.normalize_company_size
        )
        cleaned_df["country"] = cleaned_df["location"].apply(self.normalize_location)

        # Clean numeric fields
        numeric_cols = [
            "employee_count",
            "logins_last_30d",
            "contacts_in_account",
            "feature_event_count",
            "arr",
        ]

        for col in numeric_cols:
            cleaned_df[col] = safe_numeric_conversion(cleaned_df[col])

        # Convert signup_date to datetime
        cleaned_df["signup_date"] = pd.to_datetime(
            cleaned_df["signup_date"], errors="coerce"
        )

        # Handle missing values
        cleaned_df["deal_stage"] = cleaned_df["deal_stage"].fillna("Unknown")

        # Create unique company identifier
        cleaned_df["company_id"] = cleaned_df.index

        logger.info(f"Account data cleaned: {len(cleaned_df)} records")
        return cleaned_df

    def clean_outbound_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and normalize outbound dataset

        Args:
            df: Raw outbound DataFrame

        Returns:
            Cleaned outbound DataFrame
        """
        logger.info("Cleaning outbound dataset...")
        cleaned_df = df.copy()

        # Extract and standardize domains
        cleaned_df["domain_from_email"] = cleaned_df["email"].apply(
            extract_domain_from_email
        )
        cleaned_df["company_domain_clean"] = cleaned_df["company_domain"].apply(
            standardize_domain
        )

        # Use email domain if company_domain is missing
        cleaned_df["domain_clean"] = cleaned_df["company_domain_clean"].fillna(
            cleaned_df["domain_from_email"]
        )

        # Convert boolean fields
        bool_cols = ["opened", "clicked", "replied"]
        for col in bool_cols:
            # Handle various boolean representations
            cleaned_df[col] = cleaned_df[col].astype(str).str.lower()
            cleaned_df[col] = (
                cleaned_df[col]
                .map(
                    {
                        "true": True,
                        "1": True,
                        "yes": True,
                        "y": True,
                        "false": False,
                        "0": False,
                        "no": False,
                        "n": False,
                    }
                )
                .fillna(False)
            )

        # Convert send_date to datetime
        cleaned_df["send_date"] = pd.to_datetime(
            cleaned_df["send_date"], errors="coerce"
        )

        # Remove rows with invalid domains
        initial_count = len(cleaned_df)
        cleaned_df = cleaned_df[cleaned_df["domain_clean"] != ""]
        logger.info(
            f"Removed {initial_count - len(cleaned_df)} records with invalid domains"
        )

        logger.info(f"Outbound data cleaned: {len(cleaned_df)} records")
        return cleaned_df

    def match_datasets(
        self, account_df: pd.DataFrame, outbound_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Match outbound data to account data using domain matching

        Args:
            account_df: Cleaned account DataFrame
            outbound_df: Cleaned outbound DataFrame

        Returns:
            Merged DataFrame with outbound data matched to accounts
        """
        logger.info("Matching datasets on domain...")

        # Exact domain matching
        exact_matches = outbound_df.merge(
            account_df[
                [
                    "domain_clean",
                    "company_id",
                    "company_name",
                    "industry_normalized",
                    "company_size",
                    "country",
                    "arr",
                    "deal_stage",
                ]
            ],
            on="domain_clean",
            how="inner",
        )

        logger.info(f"Exact domain matches: {len(exact_matches)} records")

        # For unmatched outbound records, try fuzzy domain matching
        matched_domains = set(exact_matches["domain_clean"])
        unmatched_outbound = outbound_df[
            ~outbound_df["domain_clean"].isin(matched_domains)
        ]

        if len(unmatched_outbound) > 0:
            logger.info(
                f"Attempting fuzzy matching for {len(unmatched_outbound)} unmatched records..."
            )

            fuzzy_matches = []
            account_domains = account_df["domain_clean"].unique()

            for _, row in unmatched_outbound.iterrows():
                if row["domain_clean"]:
                    best_match = process.extractOne(
                        row["domain_clean"],
                        account_domains,
                        scorer=fuzz.ratio,
                        score_cutoff=85,
                    )

                    if best_match:
                        # Add fuzzy match to results
                        account_match = account_df[
                            account_df["domain_clean"] == best_match[0]
                        ].iloc[0]

                        match_record = row.copy()
                        match_record["company_id"] = account_match["company_id"]
                        match_record["company_name"] = account_match["company_name"]
                        match_record["industry_normalized"] = account_match[
                            "industry_normalized"
                        ]
                        match_record["company_size"] = account_match["company_size"]
                        match_record["country"] = account_match["country"]
                        match_record["arr"] = account_match["arr"]
                        match_record["deal_stage"] = account_match["deal_stage"]
                        match_record["match_type"] = "fuzzy"
                        match_record["match_score"] = best_match[1]

                        fuzzy_matches.append(match_record)

            logger.info(f"Fuzzy domain matches: {len(fuzzy_matches)} records")

            # Combine exact and fuzzy matches
            if fuzzy_matches:
                fuzzy_df = pd.DataFrame(fuzzy_matches)
                exact_matches["match_type"] = "exact"
                exact_matches["match_score"] = 100
                matched_df = pd.concat([exact_matches, fuzzy_df], ignore_index=True)
            else:
                exact_matches["match_type"] = "exact"
                exact_matches["match_score"] = 100
                matched_df = exact_matches
        else:
            exact_matches["match_type"] = "exact"
            exact_matches["match_score"] = 100
            matched_df = exact_matches

        logger.info(
            f"Total matched records: {len(matched_df)} of {len(outbound_df)} outbound records"
        )
        logger.info(f"Match rate: {len(matched_df)/len(outbound_df)*100:.1f}%")

        return matched_df

    def calculate_company_metrics(
        self, account_df: pd.DataFrame, matched_outbound_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Calculate key company-level metrics

        Args:
            account_df: Cleaned account DataFrame
            matched_outbound_df: Matched outbound DataFrame

        Returns:
            Account DataFrame with calculated metrics
        """
        logger.info("Calculating company-level metrics...")

        # Calculate outbound metrics per company
        outbound_metrics = (
            matched_outbound_df.groupby("company_id")
            .agg(
                {
                    "email": "count",
                    "opened": "sum",
                    "clicked": "sum",
                    "replied": "sum",
                    "send_date": ["min", "max"],
                    "outbound_campaign_id": "nunique",
                }
            )
            .round(3)
        )

        # Flatten column names
        outbound_metrics.columns = [
            "total_emails_sent",
            "total_opens",
            "total_clicks",
            "total_replies",
            "first_outbound_date",
            "last_outbound_date",
            "campaign_count",
        ]

        # Calculate rates
        outbound_metrics["open_rate"] = (
            outbound_metrics["total_opens"] / outbound_metrics["total_emails_sent"]
        ).fillna(0)

        outbound_metrics["click_rate"] = (
            outbound_metrics["total_clicks"] / outbound_metrics["total_emails_sent"]
        ).fillna(0)

        outbound_metrics["reply_rate"] = (
            outbound_metrics["total_replies"] / outbound_metrics["total_emails_sent"]
        ).fillna(0)

        # Calculate days since first outbound
        outbound_metrics["days_since_first_outbound"] = (
            pd.Timestamp.now() - outbound_metrics["first_outbound_date"]
        ).dt.days

        # Merge with account data
        enriched_accounts = account_df.merge(
            outbound_metrics, left_on="company_id", right_index=True, how="left"
        )

        # Fill NaN values for companies with no outbound activity
        outbound_cols = outbound_metrics.columns
        enriched_accounts[outbound_cols] = enriched_accounts[outbound_cols].fillna(0)

        # Add derived metrics
        enriched_accounts["has_outbound_activity"] = (
            enriched_accounts["total_emails_sent"] > 0
        )
        enriched_accounts["engagement_score"] = (
            enriched_accounts["open_rate"] * 0.3
            + enriched_accounts["click_rate"] * 0.4
            + enriched_accounts["reply_rate"] * 0.3
        )

        logger.info(f"Metrics calculated for {len(enriched_accounts)} companies")
        logger.info(
            f"Companies with outbound activity: {enriched_accounts['has_outbound_activity'].sum()}"
        )

        return enriched_accounts

    def save_cleaned_data(
        self,
        account_df: pd.DataFrame,
        outbound_df: pd.DataFrame,
        matched_df: pd.DataFrame,
        output_dir: str = "data/processed/",
    ):
        """
        Save cleaned datasets to processed directory

        Args:
            account_df: Cleaned account DataFrame
            outbound_df: Cleaned outbound DataFrame
            matched_df: Matched DataFrame
            output_dir: Output directory path
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Save datasets
        account_df.to_csv(output_path / "accounts_cleaned.csv", index=False)
        outbound_df.to_csv(output_path / "outbound_cleaned.csv", index=False)
        matched_df.to_csv(output_path / "outbound_matched.csv", index=False)

        logger.info(f"Cleaned datasets saved to {output_dir}")


def main():
    """Main execution function for data cleaning pipeline"""
    cleaner = DataCleaner()

    # Load and profile data
    account_df, outbound_df = cleaner.load_and_profile_data(
        "data/raw/accounts.csv", "data/raw/outbound.csv"
    )

    # Clean datasets
    account_clean = cleaner.clean_account_data(account_df)
    outbound_clean = cleaner.clean_outbound_data(outbound_df)

    # Match datasets
    matched_data = cleaner.match_datasets(account_clean, outbound_clean)

    # Calculate metrics
    enriched_accounts = cleaner.calculate_company_metrics(account_clean, matched_data)

    # Save results
    cleaner.save_cleaned_data(enriched_accounts, outbound_clean, matched_data)

    logger.info("Data cleaning pipeline completed successfully!")


if __name__ == "__main__":
    main()
