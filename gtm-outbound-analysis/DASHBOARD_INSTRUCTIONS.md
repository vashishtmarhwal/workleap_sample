# Streamlit Dashboard - Setup & Run Instructions

## Quick Start

### 1. Navigate to Project Directory
```bash
cd /Users/vashishtmarhwal/Desktop/workleap_claude/gtm-outbound-analysis
```

### 2. Install Dependencies (if not already done)
```bash
pip install streamlit plotly pandas numpy matplotlib seaborn scipy scikit-learn
```

### 3. Run the Dashboard
```bash
streamlit run dashboard/streamlit_app.py
```

The dashboard will automatically open in your default browser at `http://localhost:8501`

## Dashboard Features

### **Executive Summary Tab**
- **Key Performance Indicators**: Total companies, outbound coverage, ROI, LTV:CAC ratio
- **Key Findings**: Top statistical insights from the analysis
- **Priority Recommendations**: Actionable items for GTM optimization

### **Segment Analysis Tab**
- **Industry Performance**: Average ARR, engagement metrics by industry
- **Company Size Performance**: Metrics breakdown by company size buckets
- **Interactive Charts**: Bar charts and data tables for deep-dive analysis

### **Outbound Impact Tab**
- **Volume Metrics**: Total emails sent, opens, replies
- **Engagement Rates**: Open, click, reply rates with averages
- **Business Impact**: ARR comparison (with vs without outbound)
- **Engagement Quality**: Distribution and ARR impact by engagement buckets

### **Interactive Visualizations Tab**
- **Correlation Heatmap**: Business metrics vs outbound metrics correlations
- **ROI Analysis**: Cost vs revenue, ROI by segment
- **Performance Heatmap**: Industry vs company size performance matrix
- **Engagement Scatter**: Engagement score vs ARR with industry coloring
- **Campaign Trends**: Performance over time analysis

### **Insights & Actions Tab**
- **Key Patterns**: Automatically identified insights from data analysis
- **Recommended Actions**: Priority actions for GTM team
- **Performance Benchmarks**: Industry benchmarks and targets

## Interactive Filters (Sidebar)

### **Available Filters:**
- **Industry**: Multi-select from normalized industry categories
- **Company Size**: Filter by company size buckets
- **Region**: Multi-select by country/region
- **Employee Count Range**: Slider to set min/max employee count
- **ARR Range**: Slider to set min/max ARR values
- **Outbound Activity**: Radio button to filter by outbound participation

### **Filter Behavior:**
- Filters are applied across all tabs
- Real-time updates as you change selections
- Filter results counter shown in sidebar
- "All" option available for categorical filters

## Data Requirements

### **Expected Data Files:**
1. **Processed Data** (automatically created by Phase 1 & 2):
   - `data/processed/accounts_cleaned.csv`
   - `data/processed/outbound_cleaned.csv`
   - `data/processed/outbound_matched.csv`

2. **Analysis Results** (optional cache):
   - `results/impact_analysis_results.json`

### **Data Loading:**
- Dashboard first attempts to load cached analysis results
- If cache unavailable, runs fresh analysis (takes 30-60 seconds)
- Data is cached using Streamlit's `@st.cache_data` for performance

## Dashboard Styling

### **Custom Components:**
- **Metric Cards**: Color-coded performance indicators
- **Insight Boxes**: Blue-bordered key findings
- **Recommendation Boxes**: Green-bordered action items
- **Warning Boxes**: Yellow-bordered alerts

### **Interactive Elements:**
- **Plotly Charts**: Hover details, zoom, pan capabilities
- **Data Tables**: Sortable columns, responsive design
- **Metrics with Deltas**: Up/down indicators with colors

## Troubleshooting

### **Common Issues:**

#### **Dashboard won't start:**
```bash
# Check if Streamlit is installed
pip show streamlit

# If not installed:
pip install streamlit

# Make sure you're in the project root directory:
cd /Users/vashishtmarhwal/Desktop/workleap_claude/gtm-outbound-analysis

# Then run the dashboard:
streamlit run dashboard/streamlit_app.py
```

#### **Data loading errors:**
```bash
# Ensure you've run Phase 1 & 2 first:
# 1. Run data cleaning pipeline
python src/data_cleaning.py

# 2. Run impact analysis
python src/impact_analysis.py
```

#### **Import errors:**
```bash
# Install missing dependencies:
pip install -r requirements.txt

# Or manually install key packages:
pip install pandas numpy plotly matplotlib seaborn scipy scikit-learn fuzzywuzzy
```

#### **Empty dashboard:**
- Check that CSV files exist in `data/raw/` folder
- Verify processed data exists in `data/processed/` folder
- Try refreshing the browser page

### **Performance Tips:**
- **Large datasets**: Dashboard uses caching but may take 10-30 seconds on first load
- **Filter responsiveness**: Apply filters gradually for better performance
- **Memory usage**: Close other applications if dashboard becomes slow

## Customization Options

### **Modify Visualizations:**
Edit `dashboard/streamlit_app.py` to:
- Add new chart types
- Modify color schemes
- Change default filter values
- Add new tabs or sections

### **Update Styling:**
Modify CSS in the `st.markdown()` sections to:
- Change box colors and borders
- Adjust font sizes
- Modify spacing and layout

### **Add New Metrics:**
1. Calculate new metrics in the analysis phase
2. Add display logic in relevant dashboard functions
3. Update filter logic if needed

## Browser Compatibility

**Recommended Browsers:**
- Chrome (best performance)
- Firefox
- Safari
- Edge

**Not Recommended:**
- Internet Explorer (not supported)

## Data Privacy

- Dashboard runs locally on your machine
- No data is sent to external servers
- All analysis happens within your environment
- Browser cache stores visualization states only

## Support

If you encounter issues:

1. **Check the terminal/console** for error messages
2. **Verify data files** are in correct locations
3. **Try refreshing** the browser page
4. **Restart the Streamlit server** with `Ctrl+C` then re-run

## Next Steps

After running the dashboard:

1. **Explore different filter combinations** to identify high-performing segments
2. **Export key insights** by taking screenshots or notes
3. **Share findings** with GTM team using the visualizations
4. **Plan optimization strategies** based on the recommendations
5. **Set up regular analysis** by re-running with fresh data

---

**Dashboard Created:** Phase 3 of GTM Outbound Analysis  
**Technology:** Streamlit + Plotly + Pandas  
**Purpose:** GTM team decision-making and campaign optimization