import pandas as pd
import numpy as np

def generate_global_forecast_data():
    """
    Generates mock global EV sales forecast data (2020-2030).
    Based on trends: ~14M in 2023, ~17M in 2024, ~40M by 2030.
    """
    years = np.arange(2020, 2031)
    
    # Base scenario data (approximate millions of units)
    # 2020-2023 historical-ish data, 2024-2030 forecast
    base_sales = [3, 6.5, 10.5, 14, 17, 21, 25, 29, 33, 37, 41] 
    
    data = []
    regions = ['Global', 'China', 'Europe', 'North America', 'Rest of World']
    
    # Regional split assumptions (approximate share over time)
    # China starts high, slowly decreases share as others grow
    # Europe steady growth
    # NA starts low, grows fast
    
    for i, year in enumerate(years):
        total = base_sales[i]
        
        # Approximate regional splits
        if year <= 2024:
            china_share = 0.60 - (i * 0.01) # Starts ~60%, drops slightly
            eu_share = 0.25 - (i * 0.005)
            na_share = 0.10 + (i * 0.01)
        else:
            # Future trends
            china_share = 0.55 - ((year - 2024) * 0.02) # Drops to ~43% by 2030
            eu_share = 0.23 + ((year - 2024) * 0.005)
            na_share = 0.15 + ((year - 2024) * 0.015) # Grows to ~24% by 2030
            
        row_share = 1.0 - (china_share + eu_share + na_share)
        
        # Scenarios
        # Conservative: Slower growth
        # Aggressive: Faster growth
        
        scenarios = {
            'Base': 1.0,
            'Conservative': 0.85 if year > 2024 else 1.0,
            'Aggressive': 1.2 if year > 2024 else 1.0
        }
        
        for scenario, multiplier in scenarios.items():
            adjusted_total = total * multiplier
            
            data.append({
                'Year': year,
                'Region': 'Global',
                'Sales (Millions)': round(adjusted_total, 2),
                'Scenario': scenario
            })
            data.append({
                'Year': year,
                'Region': 'China',
                'Sales (Millions)': round(adjusted_total * china_share, 2),
                'Scenario': scenario
            })
            data.append({
                'Year': year,
                'Region': 'Europe',
                'Sales (Millions)': round(adjusted_total * eu_share, 2),
                'Scenario': scenario
            })
            data.append({
                'Year': year,
                'Region': 'North America',
                'Sales (Millions)': round(adjusted_total * na_share, 2),
                'Scenario': scenario
            })
            data.append({
                'Year': year,
                'Region': 'Rest of World',
                'Sales (Millions)': round(adjusted_total * row_share, 2),
                'Scenario': scenario
            })

    return pd.DataFrame(data)

def generate_adoption_map_data():
    """
    Generates mock adoption rate data by country for 2024.
    """
    data = [
        {'Country': 'Norway', 'Adoption Rate': 92, 'Code': 'NOR'},
        {'Country': 'Iceland', 'Adoption Rate': 71, 'Code': 'ISL'},
        {'Country': 'Sweden', 'Adoption Rate': 60, 'Code': 'SWE'},
        {'Country': 'China', 'Adoption Rate': 45, 'Code': 'CHN'},
        {'Country': 'Finland', 'Adoption Rate': 54, 'Code': 'FIN'},
        {'Country': 'Netherlands', 'Adoption Rate': 35, 'Code': 'NLD'},
        {'Country': 'Germany', 'Adoption Rate': 25, 'Code': 'DEU'},
        {'Country': 'France', 'Adoption Rate': 25, 'Code': 'FRA'},
        {'Country': 'United Kingdom', 'Adoption Rate': 25, 'Code': 'GBR'},
        {'Country': 'United States', 'Adoption Rate': 10, 'Code': 'USA'},
        {'Country': 'Canada', 'Adoption Rate': 12, 'Code': 'CAN'},
        {'Country': 'Japan', 'Adoption Rate': 4, 'Code': 'JPN'},
        {'Country': 'India', 'Adoption Rate': 2, 'Code': 'IND'},
        {'Country': 'Brazil', 'Adoption Rate': 6, 'Code': 'BRA'},
        {'Country': 'Australia', 'Adoption Rate': 8, 'Code': 'AUS'},
        {'Country': 'Thailand', 'Adoption Rate': 13, 'Code': 'THA'},
        {'Country': 'Indonesia', 'Adoption Rate': 3, 'Code': 'IDN'},
    ]
    return pd.DataFrame(data)

def generate_policy_impact_data():
    """
    Generates mock data for policy impact analysis.
    """
    data = [
        {'Factor': 'Purchase Subsidies', 'Impact Score': 85, 'Region': 'Global'},
        {'Factor': 'Charging Infrastructure', 'Impact Score': 90, 'Region': 'Global'},
        {'Factor': 'Emission Regulations', 'Impact Score': 75, 'Region': 'Global'},
        {'Factor': 'Tax Benefits', 'Impact Score': 70, 'Region': 'Global'},
        {'Factor': 'Purchase Subsidies', 'Impact Score': 95, 'Region': 'Europe'},
        {'Factor': 'Charging Infrastructure', 'Impact Score': 80, 'Region': 'Europe'},
        {'Factor': 'Emission Regulations', 'Impact Score': 90, 'Region': 'Europe'},
        {'Factor': 'Purchase Subsidies', 'Impact Score': 90, 'Region': 'China'},
        {'Factor': 'Manufacturing Support', 'Impact Score': 95, 'Region': 'China'},
        {'Factor': 'Tax Credits', 'Impact Score': 85, 'Region': 'North America'},
        {'Factor': 'Charging Infrastructure', 'Impact Score': 75, 'Region': 'North America'},
    ]
    return pd.DataFrame(data)
