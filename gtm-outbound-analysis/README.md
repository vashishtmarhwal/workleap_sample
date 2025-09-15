# GTM Outbound Analysis

Comprehensive analysis of outbound campaign impact on Annual Recurring Revenue (ARR) for Workleap GTM Engineering work sample. This project provides data cleaning, statistical analysis, and interactive dashboard capabilities for measuring outbound marketing effectiveness.

## Features

- **Data Cleaning Pipeline**: Automated normalization of industry, company size, and location data
- **Statistical Analysis**: Correlation analysis, A/B testing, and ROI calculations
- **Interactive Dashboard**: Real-time filtering and visualization of outbound campaign performance
- **Production Ready**: Complete test suite, documentation, and deployment guidelines

## Quick Start

### Prerequisites

- Python 3.9+
- pip or conda package manager

### Installation

1. Clone or download the project:
```bash
git clone <repository-url>
cd gtm-outbound-analysis
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Place your data files in the `data/raw/` directory:
   - `accounts.csv` - Company account information
   - `outbound.csv` - Outbound campaign data

### Running the Analysis

#### Option 1: Full Pipeline (Recommended)
```bash
# Run complete analysis pipeline
python src/data_cleaning.py  # Clean and normalize data
python src/impact_analysis.py  # Run statistical analysis
streamlit run dashboard/streamlit_app.py  # Launch dashboard
```

#### Option 2: Dashboard Only (if analysis already run)
```bash
streamlit run dashboard/streamlit_app.py
```

The dashboard will be available at `http://localhost:8501`

## Project Structure

```
gtm-outbound-analysis/
├── data/
│   ├── raw/                    # Original CSV files
│   └── processed/              # Cleaned datasets
├── src/
│   ├── data_cleaning.py        # Data normalization & cleaning
│   ├── impact_analysis.py      # Statistical analysis & ROI
│   ├── visualizations.py       # Plotly visualization suite
│   └── utils.py               # Utility functions
├── tests/
│   └── test_data_cleaning.py   # Test suite (79% coverage)
├── notebooks/
│   ├── 01_data_exploration.ipynb    # Data profiling
│   └── 02_impact_analysis.ipynb     # Analysis workflow
├── dashboard/
│   ├── streamlit_app.py        # Interactive dashboard
│   ├── config.py              # Dashboard configuration
│   └── README.md              # Dashboard documentation
├── docs/
│   ├── methodology.md         # Analysis methodology
│   └── part4_documentation.md # Production guidelines
├── results/                   # Cached analysis results
├── requirements.txt           # Python dependencies
└── DASHBOARD_INSTRUCTIONS.md  # Setup guide
```

## Core Features

### Data Cleaning Pipeline
- **Industry Normalization**: Maps diverse industry strings to 7 standard categories
- **Company Size Bucketing**: Standardized size segments (Small/Medium/Large/Enterprise)
- **Location Standardization**: Country-level normalization using pycountry
- **Fuzzy Matching**: Links account and outbound datasets with 85%+ accuracy

### Statistical Analysis
- **Correlation Analysis**: Measures relationship between outbound metrics and ARR
- **A/B Testing**: Compares companies with vs. without outbound activity
- **ROI Calculations**: Conservative attribution modeling with cost analysis
- **Segment Analysis**: Performance breakdown by industry and company size

### Interactive Dashboard
- **Executive Summary**: High-level KPIs and business impact metrics
- **Segment Analysis**: Industry and company size performance comparison
- **Outbound Impact**: Detailed engagement and conversion metrics
- **Interactive Visualizations**: Correlation heatmaps, ROI analysis, scatter plots
- **Actionable Insights**: Automated pattern detection and recommendations

## Testing

Run the complete test suite:
```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

Current test coverage:
- `data_cleaning.py`: 79% coverage
- `utils.py`: 100% coverage
- Total: 16 tests, all passing

## Code Quality

The project follows Python best practices:

```bash
# Format code
python -m black src/ dashboard/ --line-length=88

# Check code quality
python -m flake8 src/ --max-line-length=88 --extend-ignore=E203,W503
```

## Key Metrics & KPIs

### Business Impact
- **Campaign ROI**: Overall return on investment
- **ARR Attribution**: Revenue directly attributable to outbound
- **Customer Acquisition Cost (CAC)**: Cost per engaged company
- **LTV:CAC Ratio**: Customer lifetime value to acquisition cost

### Operational Metrics
- **Outbound Coverage**: % of companies with outbound activity
- **Engagement Rates**: Open, click, and reply rates
- **Conversion Funnel**: Email → Open → Click → Reply progression
- **Segment Performance**: ROI by industry and company size

## Data Requirements

### Account Data (accounts.csv)
Required columns:
- `company_name`: Company identifier
- `domain`: Company website domain
- `industry`: Industry classification
- `employee_count`: Number of employees
- `location`: Company location
- `arr`: Annual Recurring Revenue

### Outbound Data (outbound.csv)
Required columns:
- `domain`: Company website domain (for matching)
- `emails_sent`: Total emails sent
- `opens`, `clicks`, `replies`: Engagement metrics
- Campaign timing and contact information

## Configuration

### Dashboard Configuration
Modify `dashboard/config.py` to customize:
- Chart colors and themes
- Default filter settings
- Business metric calculations
- Performance thresholds

### Analysis Parameters
Adjust analysis settings in `src/impact_analysis.py`:
- Attribution percentages
- Cost per email assumptions
- Statistical significance thresholds
- Engagement score weightings

## Troubleshooting

### Common Issues

**Data Loading Errors:**
- Ensure CSV files are in `data/raw/` directory
- Check column names match expected format
- Verify file encoding (should be UTF-8)

**Dashboard Not Loading:**
- Run `streamlit --version` to confirm installation
- Check port 8501 is available
- Ensure analysis results exist in `results/` directory

**Import Errors:**
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check Python version is 3.9+
- Ensure PYTHONPATH includes project directory

### Getting Help

1. Check the detailed documentation in `docs/`
2. Review dashboard instructions in `DASHBOARD_INSTRUCTIONS.md`
3. Examine example notebooks in `notebooks/`
4. Run tests to verify installation: `pytest tests/ -v`

## Production Deployment

For production use, see `docs/part4_documentation.md` for:
- Scalability recommendations
- Cloud deployment guidelines
- Monitoring and alerting setup
- Security and compliance considerations

## Contributing

1. **Setup Development Environment:**
```bash
pip install -r requirements.txt
pip install black flake8 pytest-cov
```

2. **Code Standards:**
   - Use Black for formatting: `black src/ dashboard/`
   - Follow PEP 8 guidelines
   - Maintain test coverage >75%
   - Add docstrings for new functions

3. **Testing:**
   - Write tests for new features
   - Ensure all tests pass: `pytest tests/ -v`
   - Check coverage: `pytest tests/ --cov=src`

4. **Documentation:**
   - Update README for new features
   - Document methodology changes in `docs/`
   - Include examples in docstrings

## License

This project is developed for Workleap GTM Engineering work sample evaluation.

---

**Project Status**: Complete and ready for production deployment
**Last Updated**: Phase 4 completion
**Test Coverage**: 79% (data cleaning), 100% (utilities)