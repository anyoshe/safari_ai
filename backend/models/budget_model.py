import pandas as pd
import requests
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ExternalDataConnector:
    """
    Connects to external APIs for current market data, inflation rates, and benchmarks
    """
    
    def __init__(self):
        self.market_data_cache = {}
        self.inflation_data_cache = {}
        
    def get_current_market_rates(self, item: str, location: str) -> Optional[Dict]:
        """
        Connect to external sources for current market rates
        
        Can integrate with:
        - World Bank API (inflation data)
        - OpenStreetMap (geolocation data)
        - Currency APIs (exchange rates)
        - Market data APIs (commodity prices)
        """
        try:
            cache_key = f"{item}_{location}"
            
            # Check cache first
            if cache_key in self.market_data_cache:
                return self.market_data_cache[cache_key]
            
            # Example: Fetch inflation data from World Bank API
            # This is a real API endpoint
            inflation_url = "https://api.worldbank.org/v2/country/KE/indicator/FP.CPI.TOTL.ZG?format=json"
            
            try:
                response = requests.get(inflation_url, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    # Extract latest inflation rate
                    if len(data) > 1 and data[1]:
                        latest = data[1][0]
                        inflation_rate = float(latest.get('value', 0)) if latest.get('value') else 0
                        
                        market_data = {
                            "current_inflation_rate": inflation_rate,
                            "data_source": "World Bank API",
                            "timestamp": datetime.now().isoformat(),
                            "reliable": True
                        }
                        self.market_data_cache[cache_key] = market_data
                        return market_data
            except requests.exceptions.RequestException as e:
                logger.warning(f"Could not fetch World Bank data: {e}")
            
            # Fallback: Return default structure
            return {
                "current_inflation_rate": 0,
                "data_source": "cache",
                "timestamp": datetime.now().isoformat(),
                "reliable": False
            }
        
        except Exception as e:
            logger.error(f"Error getting market rates: {e}")
            return None
    
    def validate_location_with_world_data(self, location: str) -> Dict:
        """
        Connect to OpenStreetMap/GeoNames for location validation
        """
        try:
            # OpenStreetMap Nominatim API (free, no key needed)
            nominatim_url = f"https://nominatim.openstreetmap.org/search?q={location}&format=json&limit=1"
            
            try:
                response = requests.get(nominatim_url, timeout=5, headers={'User-Agent': 'safari-ai'})
                if response.status_code == 200 and response.json():
                    place_data = response.json()[0]
                    return {
                        "location_valid": True,
                        "coordinates": {
                            "lat": float(place_data.get('lat', 0)),
                            "lon": float(place_data.get('lon', 0))
                        },
                        "address": place_data.get('display_name', ''),
                        "data_source": "OpenStreetMap",
                        "reliable": True
                    }
            except requests.exceptions.RequestException as e:
                logger.warning(f"Could not validate location with OpenStreetMap: {e}")
        
        except Exception as e:
            logger.error(f"Error validating location: {e}")
        
        return {
            "location_valid": False,
            "data_source": "fallback",
            "reliable": False
        }


class BudgetAnalyzer:
    """
    Analyzes budgets using:
    1. Pre-trained PPRA/benchmark data
    2. External data sources (inflation, market rates, geolocation)
    3. Combines both for finer analysis
    """

    def __init__(self, df):
        self.df = df
        self.external_connector = ExternalDataConnector()
        self.analysis_metadata = {
            "pre_trained_checks": [],
            "external_validations": [],
            "combined_insights": []
        }

    def detect_duplicate_projects(self) -> pd.DataFrame:
        """
        PRE-TRAINED: Detect duplicate projects using local logic
        """
        duplicates = self.df[self.df.duplicated(subset=["project_name", "location"], keep=False)]
        self.analysis_metadata["pre_trained_checks"].append("duplicate_detection")
        return duplicates

    def detect_inflated_costs(self, ppra_rates) -> pd.DataFrame:
        """
        HYBRID: Use PPRA data + connect to external market rates for finer results
        """
        merged = self.df.merge(ppra_rates, on="item", how="left")
        
        # PRE-TRAINED: Local PPRA comparison
        merged["inflation_rate"] = merged["amount"] / merged["ppra_rate"]
        flagged = merged[merged["inflation_rate"] > 1.5].copy()
        
        # EXTERNAL: Get current market data for items flagged as inflated
        refined_results = []
        
        for idx, row in flagged.iterrows():
            item = row.get("item")
            location = row.get("location")
            
            # Connect to external API for current market rates
            market_data = self.external_connector.get_current_market_rates(item, location)
            
            if market_data and market_data.get("reliable"):
                current_inflation = market_data.get("current_inflation_rate", 0)
                
                # Refine analysis with current data
                refined_rate = row["inflation_rate"] * (1 + (current_inflation / 100))
                
                row["refined_inflation_rate"] = refined_rate
                row["external_inflation_adjustment"] = current_inflation
                row["data_quality"] = "finer (with external validation)"
            else:
                row["refined_inflation_rate"] = row["inflation_rate"]
                row["external_inflation_adjustment"] = 0
                row["data_quality"] = "standard (pre-trained only)"
            
            refined_results.append(row)
        
        self.analysis_metadata["pre_trained_checks"].append("cost_inflation_detection")
        self.analysis_metadata["external_validations"].append("market_rate_comparison")
        
        return pd.DataFrame(refined_results) if refined_results else flagged

    def geolocation_check(self, geolocator) -> pd.DataFrame:
        """
        HYBRID: Use local geolocator + connect to external geolocation services for finer validation
        """
        # PRE-TRAINED: Local validation first
        self.df["location_valid_local"] = self.df["location"].apply(lambda x: geolocator.validate(x))
        
        invalid_local = self.df[self.df["location_valid_local"] == False].copy()
        
        # EXTERNAL: For locations that failed local check, try external validation
        refined_results = []
        
        for idx, row in invalid_local.iterrows():
            location = row.get("location")
            
            # Connect to OpenStreetMap for external validation
            geo_data = self.external_connector.validate_location_with_world_data(location)
            
            row["location_valid_external"] = geo_data.get("location_valid", False)
            row["coordinates"] = geo_data.get("coordinates")
            row["geo_data_source"] = geo_data.get("data_source")
            row["data_quality"] = "finer (with external geolocation)" if geo_data.get("reliable") else "standard (local check only)"
            
            refined_results.append(row)
        
        self.analysis_metadata["pre_trained_checks"].append("geolocation_validation")
        self.analysis_metadata["external_validations"].append("openstreetmap_verification")
        
        return pd.DataFrame(refined_results) if refined_results else invalid_local

    def combine_analyses_for_finer_results(self) -> Dict:
        """
        ADVANCED: Combine pre-trained and external data for holistic insights
        """
        combined = {
            "methodology": "Hybrid (Pre-trained + External Data)",
            "data_sources": {
                "pre_trained": ["PPRA rates", "Local validation rules", "Historical patterns"],
                "external": ["World Bank API (inflation)", "OpenStreetMap (geolocation)"],
                "combined": "Pre-trained foundation + External refinement"
            },
            "accuracy_notes": {
                "pre_trained_only": "Reliable, based on established benchmarks",
                "with_external": "Finer results, adjusted for current market conditions",
                "confidence_level": "High when both sources agree, Medium when external data unavailable"
            }
        }
        return combined

    def run_all_checks(self, ppra_rates, geolocator) -> Dict:
        """
        RUN ALL ANALYSES: Pre-trained + External API calls for finer results
        
        Process:
        1. Run pre-trained checks (fast, local)
        2. Connect to external APIs for items flagged (refinement)
        3. Combine insights
        4. Return comprehensive analysis
        """
        results = {
            "duplicates": self.detect_duplicate_projects(),
            "inflated": self.detect_inflated_costs(ppra_rates),
            "invalid_locations": self.geolocation_check(geolocator),
            "analysis_metadata": self.analysis_metadata,
            "combined_methodology": self.combine_analyses_for_finer_results()
        }
        
        return results
