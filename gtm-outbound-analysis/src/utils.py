"""
Utility functions for GTM outbound analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import re
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def profile_dataframe(df: pd.DataFrame, name: str) -> Dict:
    """
    Generate comprehensive data profile for a DataFrame

    Args:
        df: DataFrame to profile
        name: Name identifier for the dataset

    Returns:
        Dictionary containing profile statistics
    """
    profile = {
        "name": name,
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": df.dtypes.to_dict(),
        "null_counts": df.isnull().sum().to_dict(),
        "null_percentages": (df.isnull().sum() / len(df) * 100).to_dict(),
        "duplicate_rows": df.duplicated().sum(),
        "memory_usage": df.memory_usage(deep=True).sum(),
    }

    # Numeric column statistics
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        profile["numeric_stats"] = df[numeric_cols].describe().to_dict()

    # String column statistics
    string_cols = df.select_dtypes(include=["object"]).columns
    if len(string_cols) > 0:
        profile["string_stats"] = {}
        for col in string_cols:
            profile["string_stats"][col] = {
                "unique_count": df[col].nunique(),
                "unique_values": df[col].value_counts().head(10).to_dict(),
            }

    logger.info(
        f"Profile generated for {name}: {df.shape[0]} rows, {df.shape[1]} columns"
    )
    return profile


def standardize_domain(domain: str) -> str:
    """
    Standardize domain format for matching

    Args:
        domain: Raw domain string

    Returns:
        Cleaned domain string
    """
    if pd.isna(domain) or domain == "":
        return ""

    # Convert to lowercase and strip whitespace
    domain = str(domain).lower().strip()

    # Remove http/https and www prefixes
    domain = re.sub(r"^https?://", "", domain)
    domain = re.sub(r"^www\.", "", domain)

    # Remove trailing slashes and paths
    domain = domain.split("/")[0]

    # Remove email prefixes (everything before @)
    if "@" in domain:
        domain = domain.split("@")[1]

    return domain


def extract_domain_from_email(email: str) -> str:
    """
    Extract domain from email address

    Args:
        email: Email address

    Returns:
        Domain part of email
    """
    if pd.isna(email) or email == "":
        return ""

    try:
        return email.split("@")[1].lower().strip()
    except (IndexError, AttributeError):
        return ""


def calculate_data_quality_score(df: pd.DataFrame) -> float:
    """
    Calculate overall data quality score for a DataFrame

    Args:
        df: DataFrame to assess

    Returns:
        Quality score between 0 and 1
    """
    if df.empty:
        return 0.0

    # Completeness score (1 - null percentage)
    null_rate = df.isnull().sum().sum() / (df.shape[0] * df.shape[1])
    completeness = 1 - null_rate

    # Uniqueness score (based on duplicate rows)
    uniqueness = 1 - (df.duplicated().sum() / len(df))

    # Simple weighted average
    quality_score = (completeness * 0.7) + (uniqueness * 0.3)

    return min(max(quality_score, 0.0), 1.0)


def validate_required_columns(
    df: pd.DataFrame, required_cols: List[str], dataset_name: str
) -> bool:
    """
    Validate that DataFrame contains required columns

    Args:
        df: DataFrame to validate
        required_cols: List of required column names
        dataset_name: Name of dataset for error messages

    Returns:
        True if all required columns present

    Raises:
        ValueError: If required columns are missing
    """
    missing_cols = set(required_cols) - set(df.columns)
    if missing_cols:
        raise ValueError(f"{dataset_name} missing required columns: {missing_cols}")

    logger.info(f"{dataset_name} contains all required columns")
    return True


def safe_numeric_conversion(series: pd.Series, default_value: float = 0.0) -> pd.Series:
    """
    Safely convert series to numeric, handling errors gracefully

    Args:
        series: Pandas series to convert
        default_value: Value to use for conversion errors

    Returns:
        Numeric series
    """
    return pd.to_numeric(series, errors="coerce").fillna(default_value)
