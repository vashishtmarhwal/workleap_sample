"""
Test suite for data cleaning module
"""
import pytest
import pandas as pd
import numpy as np
from unittest.mock import patch, mock_open
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_cleaning import DataCleaner
from utils import (
    profile_dataframe, 
    standardize_domain, 
    extract_domain_from_email,
    validate_required_columns,
    safe_numeric_conversion,
    calculate_data_quality_score
)


class TestUtils:
    """Test utility functions"""
    
    def test_standardize_domain(self):
        """Test domain standardization"""
        test_cases = [
            ('https://www.example.com/', 'example.com'),
            ('HTTP://EXAMPLE.COM', 'example.com'),
            ('www.example.com', 'example.com'),
            ('user@example.com', 'example.com'),
            ('example.com/path', 'example.com'),
            ('', ''),
            (None, ''),
            ('   EXAMPLE.COM   ', 'example.com')
        ]
        
        for input_domain, expected in test_cases:
            assert standardize_domain(input_domain) == expected
    
    def test_extract_domain_from_email(self):
        """Test email domain extraction"""
        test_cases = [
            ('user@example.com', 'example.com'),
            ('test.user@DOMAIN.COM', 'domain.com'),
            ('invalid-email', ''),
            ('', ''),
            (None, ''),
            ('user@', ''),
            ('@domain.com', 'domain.com')
        ]
        
        for email, expected in test_cases:
            assert extract_domain_from_email(email) == expected
    
    def test_safe_numeric_conversion(self):
        """Test safe numeric conversion"""
        test_series = pd.Series(['1', '2.5', 'invalid', '', None, 10])
        result = safe_numeric_conversion(test_series, default_value=0)
        
        expected = pd.Series([1.0, 2.5, 0.0, 0.0, 0.0, 10.0])
        pd.testing.assert_series_equal(result, expected)
    
    def test_calculate_data_quality_score(self):
        """Test data quality score calculation"""
        # Perfect data
        perfect_df = pd.DataFrame({
            'a': [1, 2, 3, 4],
            'b': ['x', 'y', 'z', 'w']
        })
        assert calculate_data_quality_score(perfect_df) == 1.0
        
        # Data with nulls
        null_df = pd.DataFrame({
            'a': [1, None, 3, 4],
            'b': ['x', 'y', None, 'w']
        })
        score = calculate_data_quality_score(null_df)
        assert 0 < score < 1
        
        # Empty dataframe
        empty_df = pd.DataFrame()
        assert calculate_data_quality_score(empty_df) == 0.0
    
    def test_validate_required_columns(self):
        """Test required columns validation"""
        df = pd.DataFrame({'a': [1, 2], 'b': [3, 4]})
        
        # Should pass
        assert validate_required_columns(df, ['a', 'b'], "test") == True
        
        # Should fail
        with pytest.raises(ValueError):
            validate_required_columns(df, ['a', 'b', 'c'], "test")
    
    def test_profile_dataframe(self):
        """Test dataframe profiling"""
        df = pd.DataFrame({
            'numeric': [1, 2, 3, None],
            'string': ['a', 'b', 'a', None],
            'mixed': [1, 'b', 3, None]
        })
        
        profile = profile_dataframe(df, "test")
        
        assert profile['name'] == "test"
        assert profile['shape'] == (4, 3)
        assert 'null_counts' in profile
        assert 'null_percentages' in profile
        assert 'numeric_stats' in profile
        assert 'string_stats' in profile


class TestDataCleaner:
    """Test DataCleaner class"""
    
    @pytest.fixture
    def cleaner(self):
        """Create DataCleaner instance for testing"""
        return DataCleaner()
    
    @pytest.fixture
    def sample_account_data(self):
        """Create sample account data for testing"""
        return pd.DataFrame({
            'company_name': ['TechCorp', 'HealthInc', 'FinanceMax'],
            'domain': ['techcorp.com', 'healthinc.org', 'financemax.net'],
            'employee_count': [100, '250', 'invalid'],
            'location': ['USA', 'Canada', 'UK'],
            'industry': ['Technology', 'Healthcare', 'Financial Services'],
            'logins_last_30d': [150, 200, 75],
            'contacts in account': [5, 8, 3],
            'feature_event_count': [1000, 1500, 500],
            'deal_stage': ['Qualified', 'Proposal', None],
            'arr': [50000, 75000, 30000],
            'signup_date': ['2023-01-15', '2023-02-20', '2023-03-10']
        })
    
    @pytest.fixture
    def sample_outbound_data(self):
        """Create sample outbound data for testing"""
        return pd.DataFrame({
            'email': ['user1@techcorp.com', 'user2@healthinc.org', 'user3@financemax.net'],
            'name': ['John Doe', 'Jane Smith', 'Bob Johnson'],
            'company_domain': ['techcorp.com', 'healthinc.org', 'financemax.net'],
            'outbound_campaign_id': ['camp1', 'camp2', 'camp1'],
            'send_date': ['2023-06-01', '2023-06-02', '2023-06-03'],
            'opened': [True, False, True],
            'clicked': [True, False, False],
            'replied': [False, False, True]
        })
    
    def test_normalize_industry(self, cleaner):
        """Test industry normalization"""
        test_cases = [
            ('Technology', 'Technology'),
            ('software', 'Technology'),
            ('Healthcare', 'Healthcare'),
            ('medical device', 'Healthcare'),
            ('Financial Services', 'Finance'),
            ('banking', 'Finance'),
            ('Unknown Industry', 'Other'),
            ('', 'Other'),
            (None, 'Other')
        ]
        
        for input_industry, expected in test_cases:
            assert cleaner.normalize_industry(input_industry) == expected
    
    def test_normalize_company_size(self, cleaner):
        """Test company size normalization"""
        test_cases = [
            (25, 'Small (1-50)'),
            (100, 'Medium (51-250)'),
            (500, 'Large (251-1000)'),
            (2000, 'Enterprise (1000+)'),
            (0, 'Unknown'),
            (-5, 'Unknown'),
            (None, 'Unknown')
        ]
        
        for input_size, expected in test_cases:
            assert cleaner.normalize_company_size(input_size) == expected
    
    def test_normalize_location(self, cleaner):
        """Test location normalization"""
        test_cases = [
            ('USA', 'United States'),
            ('United States', 'United States'),
            ('US', 'United States'),
            ('Canada', 'Canada'),
            ('UK', 'United Kingdom'),
            ('New York, USA', 'United States'),
            ('Unknown Country', 'Other'),
            ('', 'Unknown'),
            (None, 'Unknown')
        ]
        
        for input_location, expected in test_cases:
            result = cleaner.normalize_location(input_location)
            assert result == expected, f"Failed for {input_location}: got {result}, expected {expected}"
    
    def test_clean_account_data(self, cleaner, sample_account_data):
        """Test account data cleaning"""
        cleaned = cleaner.clean_account_data(sample_account_data)
        
        # Check new columns were added
        expected_new_cols = ['domain_clean', 'industry_normalized', 'company_size', 'country', 'company_id']
        for col in expected_new_cols:
            assert col in cleaned.columns
        
        # Check data types
        assert cleaned['signup_date'].dtype == 'datetime64[ns]'
        assert cleaned['employee_count'].dtype in ['int64', 'float64']
        
        # Check normalization worked
        assert cleaned['industry_normalized'].iloc[0] == 'Technology'
        assert cleaned['company_size'].iloc[0] == 'Medium (51-250)'
        assert cleaned['country'].iloc[0] == 'United States'
        
        # Check missing values handled
        assert cleaned['deal_stage'].isnull().sum() == 0
    
    def test_clean_outbound_data(self, cleaner, sample_outbound_data):
        """Test outbound data cleaning"""
        cleaned = cleaner.clean_outbound_data(sample_outbound_data)
        
        # Check new columns were added
        expected_new_cols = ['domain_from_email', 'company_domain_clean', 'domain_clean']
        for col in expected_new_cols:
            assert col in cleaned.columns
        
        # Check data types
        assert cleaned['send_date'].dtype == 'datetime64[ns]'
        assert cleaned['opened'].dtype == 'bool'
        assert cleaned['clicked'].dtype == 'bool'
        assert cleaned['replied'].dtype == 'bool'
        
        # Check domain extraction worked
        assert cleaned['domain_from_email'].iloc[0] == 'techcorp.com'
        assert cleaned['domain_clean'].iloc[0] == 'techcorp.com'
    
    def test_match_datasets(self, cleaner, sample_account_data, sample_outbound_data):
        """Test dataset matching"""
        # Clean data first
        account_clean = cleaner.clean_account_data(sample_account_data)
        outbound_clean = cleaner.clean_outbound_data(sample_outbound_data)
        
        # Match datasets
        matched = cleaner.match_datasets(account_clean, outbound_clean)
        
        # Check matching worked
        assert len(matched) == 3  # All outbound records should match
        assert 'company_id' in matched.columns
        assert 'match_type' in matched.columns
        assert 'match_score' in matched.columns
        
        # Check all matches are exact
        assert (matched['match_type'] == 'exact').all()
        assert (matched['match_score'] == 100).all()
    
    def test_calculate_company_metrics(self, cleaner, sample_account_data, sample_outbound_data):
        """Test company metrics calculation"""
        # Clean and match data first
        account_clean = cleaner.clean_account_data(sample_account_data)
        outbound_clean = cleaner.clean_outbound_data(sample_outbound_data)
        matched = cleaner.match_datasets(account_clean, outbound_clean)
        
        # Calculate metrics
        enriched = cleaner.calculate_company_metrics(account_clean, matched)
        
        # Check new columns were added
        expected_cols = [
            'total_emails_sent', 'total_opens', 'total_clicks', 'total_replies',
            'open_rate', 'click_rate', 'reply_rate', 'has_outbound_activity',
            'engagement_score'
        ]
        for col in expected_cols:
            assert col in enriched.columns
        
        # Check metrics calculation
        # Company 0 should have outbound activity
        company_0 = enriched[enriched['company_id'] == 0].iloc[0]
        assert company_0['has_outbound_activity'] == True
        assert company_0['total_emails_sent'] == 1
        assert company_0['total_opens'] == 1
        assert company_0['open_rate'] == 1.0
    
    @patch('pandas.read_csv')
    def test_load_and_profile_data(self, mock_read_csv, cleaner, sample_account_data, sample_outbound_data):
        """Test data loading and profiling"""
        # Mock CSV reading
        mock_read_csv.side_effect = [sample_account_data, sample_outbound_data]
        
        # Load data
        account_df, outbound_df = cleaner.load_and_profile_data("fake_account.csv", "fake_outbound.csv")
        
        # Check data was loaded
        assert len(account_df) == 3
        assert len(outbound_df) == 3
        
        # Check CSV was called correctly
        assert mock_read_csv.call_count == 2
    
    @patch('pathlib.Path.mkdir')
    @patch('pandas.DataFrame.to_csv')
    def test_save_cleaned_data(self, mock_to_csv, mock_mkdir, cleaner):
        """Test saving cleaned data"""
        # Create sample dataframes
        df1 = pd.DataFrame({'a': [1, 2]})
        df2 = pd.DataFrame({'b': [3, 4]})
        df3 = pd.DataFrame({'c': [5, 6]})
        
        # Save data
        cleaner.save_cleaned_data(df1, df2, df3, "test_output/")
        
        # Check mkdir was called
        mock_mkdir.assert_called_once()
        
        # Check to_csv was called 3 times
        assert mock_to_csv.call_count == 3


class TestIntegration:
    """Integration tests for full pipeline"""
    
    def test_full_pipeline(self):
        """Test complete data cleaning pipeline"""
        # Create more comprehensive test data
        account_data = pd.DataFrame({
            'company_name': ['TechCorp Inc.', 'Health Systems LLC', 'Finance Partners'],
            'domain': ['www.techcorp.com', 'healthsys.org', 'finance-partners.net'],
            'employee_count': [150, 300, 50],
            'location': ['San Francisco, USA', 'Toronto, Canada', 'London, UK'],
            'industry': ['Software Development', 'Medical Device', 'Financial Planning'],
            'logins_last_30d': [200, 150, 75],
            'contacts_in_account': [8, 12, 4],
            'feature_event_count': [2000, 1500, 800],
            'deal_stage': ['Qualified', 'Proposal', 'Closed Won'],
            'arr': [80000, 120000, 45000],
            'signup_date': ['2023-01-15', '2023-02-20', '2023-03-10']
        })
        
        outbound_data = pd.DataFrame({
            'email': [
                'john@techcorp.com', 'jane@techcorp.com',
                'doctor@healthsys.org', 'nurse@healthsys.org',
                'advisor@finance-partners.net'
            ],
            'name': ['John Doe', 'Jane Smith', 'Dr. Brown', 'Nurse Johnson', 'Financial Advisor'],
            'company_domain': ['techcorp.com', 'techcorp.com', 'healthsys.org', 'healthsys.org', 'finance-partners.net'],
            'outbound_campaign_id': ['camp1', 'camp1', 'camp2', 'camp2', 'camp3'],
            'send_date': ['2023-06-01', '2023-06-01', '2023-06-02', '2023-06-02', '2023-06-03'],
            'opened': [True, True, False, True, True],
            'clicked': [True, False, False, True, False],
            'replied': [False, True, False, False, True]
        })
        
        # Run full pipeline
        cleaner = DataCleaner()
        
        # Clean datasets
        account_clean = cleaner.clean_account_data(account_data)
        outbound_clean = cleaner.clean_outbound_data(outbound_data)
        
        # Match datasets
        matched = cleaner.match_datasets(account_clean, outbound_clean)
        
        # Calculate metrics
        enriched = cleaner.calculate_company_metrics(account_clean, matched)
        
        # Validate final results
        assert len(enriched) == 3  # All companies preserved
        assert enriched['has_outbound_activity'].sum() == 3  # All have outbound activity
        
        # Check specific metrics for first company (TechCorp)
        techcorp = enriched[enriched['company_name'] == 'TechCorp Inc.'].iloc[0]
        assert techcorp['total_emails_sent'] == 2
        assert techcorp['total_opens'] == 2
        assert techcorp['total_replies'] == 1
        assert techcorp['open_rate'] == 1.0
        assert techcorp['reply_rate'] == 0.5
        
        # Check industry normalization
        assert techcorp['industry_normalized'] == 'Technology'
        
        # Check company size
        assert techcorp['company_size'] == 'Medium (51-250)'
        
        # Check country normalization
        assert techcorp['country'] == 'United States'