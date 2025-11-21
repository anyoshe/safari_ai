"""
PPRA Validation Utility
Handles PPRA (Public Procurement Regulatory Authority) rate comparisons
"""

import pandas as pd
import logging

logger = logging.getLogger(__name__)


class PPRAValidator:
    """
    Validates budget and procurement data against PPRA standard rates
    """
    
    def __init__(self):
        # Sample PPRA rates - in production, fetch from PPRA database
        self.ppra_rates = {
            'equipment': 50000,
            'supplies': 5000,
            'furniture': 15000,
            'vehicles': 200000,
            'technology': 30000,
            'consulting': 25000,
            'construction': 100000,
            'maintenance': 10000
        }
    
    def get_sample_rates(self) -> pd.DataFrame:
        """
        Get sample PPRA rates as dataframe
        In production, this would query the actual PPRA database
        """
        rates = []
        for item, rate in self.ppra_rates.items():
            rates.append({
                'item': item,
                'ppra_rate': rate,
                'category': 'standard',
                'last_updated': '2024-01-01'
            })
        return pd.DataFrame(rates)
    
    def validate_against_ppra(self, amount: float, item_type: str) -> dict:
        """
        Validate a single amount against PPRA rates
        
        Returns:
        {
            'valid': bool,
            'ppra_rate': float,
            'variance': float,
            'variance_percentage': float,
            'status': 'within_limits'/'flagged'
        }
        """
        if item_type.lower() not in self.ppra_rates:
            return {
                'valid': False,
                'reason': f'Item type "{item_type}" not found in PPRA rates'
            }
        
        ppra_rate = self.ppra_rates[item_type.lower()]
        variance = amount - ppra_rate
        variance_pct = (variance / ppra_rate * 100) if ppra_rate > 0 else 0
        
        # Flag if variance > 50%
        is_flagged = abs(variance_pct) > 50
        
        return {
            'valid': True,
            'ppra_rate': ppra_rate,
            'amount': amount,
            'variance': variance,
            'variance_percentage': round(variance_pct, 2),
            'status': 'flagged' if is_flagged else 'within_limits',
            'recommendation': f'Variance is {abs(variance_pct):.1f}% - {"REVIEW REQUIRED" if is_flagged else "acceptable"}'
        }
    
    def batch_validate(self, df: pd.DataFrame, amount_col: str, item_col: str) -> pd.DataFrame:
        """
        Validate multiple records at once
        
        Args:
            df: Dataframe with budget data
            amount_col: Column name with amounts
            item_col: Column name with item types
        
        Returns:
            Original dataframe with added validation columns
        """
        df = df.copy()
        
        validations = []
        for idx, row in df.iterrows():
            result = self.validate_against_ppra(row[amount_col], row[item_col])
            validations.append(result)
        
        validation_df = pd.DataFrame(validations)
        return pd.concat([df, validation_df], axis=1)
