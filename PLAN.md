# GTM Engineering Work Sample - Project Plan

## Overview
Analysis of outbound campaign impact on ARR using account and outbound datasets. Focus on data cleanup, impact analysis, visualization, and actionable insights for GTM teams.

## Phase 1: Data Infrastructure & Cleanup (Part 1)
**Duration**: 45 minutes
**Deliverables**: Clean, normalized datasets with key metrics

### Tech Stack
- **Language**: Python 3.9+
- **Data Processing**: pandas, numpy
- **Data Validation**: Great Expectations or custom validation functions
- **String Matching**: fuzzywuzzy, difflib
- **Testing**: pytest, pandas.testing
- **Environment**: Jupyter Notebook for exploration + .py scripts for production code

### Tasks
1. **Data Ingestion & Exploration**
   - Load CSV files using pandas
   - Perform initial data profiling (shape, dtypes, null values, duplicates)
   - Document data quality issues

2. **Data Cleaning & Normalization**
   - **Industry Bucketing**: Normalize to 5-7 standard categories (Technology, Healthcare, Finance, Manufacturing, Professional Services, Retail, Other)
   - **Company Size Bucketing**: Small (1-50), Medium (51-250), Large (251-1000), Enterprise (1000+)
   - **Location Normalization**: Country-level standardization using pycountry
   - **Domain Matching**: Fuzzy matching between datasets using domain keys

3. **Feature Engineering**
   - Calculate engagement rates (open%, click%, reply%)
   - Create company-level aggregations from outbound data
   - Generate time-based features (days since signup, campaign recency)
   - Compute ARR growth metrics

4. **Data Validation & Testing**
   - Unit tests for normalization functions
   - Data integrity checks (referential integrity, value ranges)
   - Coverage tests ensuring all records are properly categorized

## Phase 2: Impact Analysis & Modeling (Part 2)
**Duration**: 45 minutes
**Deliverables**: Statistical analysis of outbound impact on ARR

### Tech Stack
- **Analysis**: pandas, scipy.stats, scikit-learn
- **Causal Inference**: Basic before/after analysis, cohort analysis
- **Visualization**: matplotlib, seaborn, plotly
- **Statistical Testing**: scipy for significance testing

### Tasks
1. **Impact Definition & Methodology**
   - Define "impact" as ARR change correlation with outbound engagement
   - Establish baseline: companies with no outbound vs. those with outbound
   - Create matched cohorts based on industry, size, signup date

2. **Statistical Analysis**
   - Correlation analysis between outbound metrics and ARR changes
   - Segmentation analysis by industry, company size, geography
   - Conversion funnel analysis from outbound touch to ARR increase
   - Time-to-impact analysis

3. **Key Metrics Calculation**
   - ARR attribution to outbound campaigns
   - Customer acquisition cost (CAC) from outbound
   - Lifetime value impact
   - Campaign ROI by segment

4. **Insights Generation**
   - Identify highest-performing segments
   - Campaign effectiveness patterns
   - Optimization opportunities

## Phase 3: Dashboard & Visualization (Part 3)
**Duration**: 25 minutes
**Deliverables**: Interactive dashboard/notebook with GTM-focused visualizations

### Tech Stack
- **Web Framework**: Streamlit (lightweight, fast deployment)
- **Alternative**: Jupyter Widgets + Voilà for notebook-based dashboard
- **Visualization**: plotly (interactive), seaborn/matplotlib (static)
- **Deployment**: Local streamlit app or notebook export

### Dashboard Components
1. **Executive Summary Panel**
   - Overall outbound ROI
   - Total ARR attributed to outbound
   - Key performance indicators

2. **Segment Analysis**
   - Industry performance matrix
   - Company size impact comparison
   - Geographic performance map

3. **Campaign Performance**
   - Conversion funnel visualization
   - Campaign effectiveness scorecard
   - Time-to-impact analysis

4. **Interactive Filters**
   - Industry bucket selector
   - Company size range slider
   - Date range picker
   - Campaign type filter

## Phase 4: Documentation & Testing (Part 4)
**Duration**: 5 minutes
**Deliverables**: Comprehensive documentation and test suite

### Tech Stack
- **Documentation**: Markdown, docstrings
- **Code Quality**: black (formatting), flake8 (linting)
- **Testing**: pytest with coverage reporting

### Documentation Content
1. **Technical Documentation**
   - Bucketing logic rationale
   - Impact definition and methodology
   - Data quality assumptions and limitations

2. **Business Documentation**
   - KPIs for production monitoring
   - Recommended actions based on findings
   - Pipeline improvement roadmap

3. **Code Documentation**
   - Function docstrings
   - README with setup instructions
   - Requirements.txt with pinned versions

## Project Structure
```
gtm-outbound-analysis/
├── data/
│   ├── raw/                    # Original CSV files
│   └── processed/              # Clean datasets
├── src/
│   ├── data_cleaning.py        # Part 1 code
│   ├── impact_analysis.py      # Part 2 code
│   ├── visualizations.py       # Visualization functions
│   └── utils.py               # Helper functions
├── tests/
│   ├── test_data_cleaning.py
│   └── test_analysis.py
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_impact_analysis.ipynb
│   └── 03_dashboard.ipynb
├── dashboard/
│   └── streamlit_app.py       # Part 3 dashboard
├── docs/
│   └── methodology.md         # Part 4 documentation
├── requirements.txt
├── README.md
└── PLAN.md
```

## AI Integration Strategy
- **Data Profiling**: Use AI to identify data quality patterns and suggest normalization rules
- **Feature Engineering**: AI-assisted feature selection and creation
- **Insight Generation**: LLM-powered analysis of statistical findings for business recommendations
- **Code Generation**: AI-assisted code creation with human validation
- **Documentation**: AI-generated documentation with manual refinement

## Success Criteria
1. **Data Quality**: >95% of records successfully normalized and matched
2. **Statistical Significance**: Clear evidence of outbound impact with p<0.05
3. **Business Value**: Actionable insights for GTM team optimization
4. **Technical Quality**: 90%+ test coverage, clean code standards
5. **Presentation Ready**: Clear visualizations suitable for executive audience

## Risk Mitigation
- **Data Quality Issues**: Implement robust validation and fallback logic
- **Limited Time**: Prioritize core analysis over advanced modeling
- **Technical Complexity**: Use proven, simple technologies over experimental tools
- **Unclear Requirements**: Make reasonable assumptions and document them clearly