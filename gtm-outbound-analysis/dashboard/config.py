"""
Dashboard configuration settings
"""

# Dashboard settings
DASHBOARD_CONFIG = {
    "title": "GTM Outbound Impact Analysis",
    "page_icon": None,
    "layout": "wide",
    "sidebar_state": "expanded",
}

# Color scheme
COLORS = {
    "primary": "#1f77b4",
    "secondary": "#ff7f0e",
    "success": "#2ca02c",
    "warning": "#ffc107",
    "danger": "#d62728",
    "info": "#17a2b8",
    "light": "#f8f9fa",
    "dark": "#343a40",
}

# Performance thresholds
PERFORMANCE_THRESHOLDS = {
    "roi": {
        "excellent": 200,  # 200%+ ROI
        "good": 100,  # 100-200% ROI
        "moderate": 0,  # 0-100% ROI
    },
    "ltv_cac": {
        "excellent": 5,  # 5x+ ratio
        "good": 3,  # 3-5x ratio
        "moderate": 1,  # 1-3x ratio
    },
    "engagement": {
        "open_rate": {
            "excellent": 0.25,  # 25%+
            "good": 0.15,  # 15-25%
            "moderate": 0.05,  # 5-15%
        },
        "click_rate": {
            "excellent": 0.05,  # 5%+
            "good": 0.02,  # 2-5%
            "moderate": 0.005,  # 0.5-2%
        },
        "reply_rate": {
            "excellent": 0.02,  # 2%+
            "good": 0.01,  # 1-2%
            "moderate": 0.005,  # 0.5-1%
        },
    },
}

# Default filter values
DEFAULT_FILTERS = {
    "industries": ["All"],
    "company_sizes": ["All"],
    "countries": ["All"],
    "outbound_filter": "All Companies",
}

# Chart configurations
CHART_CONFIG = {
    "default_height": 400,
    "default_width": 600,
    "color_palette": [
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
    ],
}

# Data display settings
DISPLAY_CONFIG = {
    "max_table_rows": 100,
    "decimal_places": 2,
    "currency_format": "${:,.0f}",
    "percentage_format": "{:.1f}%",
    "number_format": "{:,}",
}
