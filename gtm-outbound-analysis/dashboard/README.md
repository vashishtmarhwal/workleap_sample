# GTM Outbound Analysis Dashboard

Interactive Streamlit dashboard for analyzing outbound campaign impact on ARR.

## Features

### Executive Summary
- Key performance indicators (KPIs)
- Statistical insights and findings
- Priority recommendations for GTM team

### Segment Analysis
- Industry performance breakdown
- Company size performance analysis
- Interactive charts and data tables

### Outbound Impact Metrics
- Campaign volume and engagement metrics
- Business impact comparison (with vs without outbound)
- Engagement quality distribution analysis

### Interactive Visualizations
- Correlation heatmaps
- ROI analysis dashboards
- Performance heatmaps by segment
- Engagement vs ARR scatter plots

### Insights & Actions
- Data-driven patterns and insights
- Actionable recommendations
- Performance benchmarks and targets

## Interactive Filters

**Sidebar Controls:**
- Industry selection (multi-select)
- Company size filtering
- Geographic region filtering
- Employee count range slider
- ARR range slider
- Outbound activity filter

## Quick Start

```bash
# Navigate to project directory
cd gtm-outbound-analysis

# Run the dashboard
streamlit run dashboard/streamlit_app.py
```

Dashboard opens at: `http://localhost:8501`

## Dashboard Structure

```
dashboard/
├── streamlit_app.py    # Main dashboard application
├── config.py          # Configuration settings
└── README.md          # This file
```

## Customization

Edit `streamlit_app.py` to:
- Add new visualizations
- Modify filter options
- Update styling and colors
- Add new tabs or sections

Edit `config.py` to:
- Change performance thresholds
- Update color schemes
- Modify default settings

## User Experience

- **Responsive Design**: Works on desktop and tablet
- **Interactive Charts**: Hover details, zoom, pan
- **Real-time Filtering**: Instant updates across all tabs
- **Performance Optimized**: Cached data loading
- **Export Ready**: Screenshots and data export capabilities

## Technical Details

**Built with:**
- Streamlit 1.25+
- Plotly 5.15+
- Pandas 2.0+
- NumPy 1.24+

**Features:**
- Cached data loading for performance
- Responsive layout design
- Interactive Plotly visualizations
- Custom CSS styling
- Error handling and validation

## Usage Tips

1. **Start with Executive Summary** for high-level insights
2. **Use filters strategically** to identify high-performing segments
3. **Explore Interactive Visualizations** for detailed analysis
4. **Check Insights & Actions** for specific recommendations
5. **Export key charts** for presentations and reports