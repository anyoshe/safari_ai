"""
Geolocation Utility
Handles location validation and geographic verification
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class Geolocation:
    """
    Validates geographic locations and provides coordinates
    """
    
    def __init__(self):
        # Sample valid locations in Kenya
        self.valid_locations = {
            'Nairobi': {'lat': -1.2921, 'lon': 36.8219},
            'Mombasa': {'lat': -4.0435, 'lon': 39.6682},
            'Kisumu': {'lat': -0.1022, 'lon': 34.7617},
            'Nakuru': {'lat': -0.3031, 'lon': 36.0800},
            'Kericho': {'lat': -0.3667, 'lon': 35.2833},
            'Nyeri': {'lat': -0.4167, 'lon': 36.9500},
            'Eldoret': {'lat': 0.5143, 'lon': 35.2799},
            'Thika': {'lat': -1.0333, 'lon': 37.0833},
            'Malindi': {'lat': -3.2167, 'lon': 40.1167},
            'Kilifi': {'lat': -3.6333, 'lon': 39.8500}
        }
    
    def validate(self, location: str) -> bool:
        """
        Validate if location is recognized
        
        In production, this would:
        1. Query geographic databases
        2. Check against OpenStreetMap
        3. Verify administrative divisions
        """
        if not location:
            return False
        
        # Check exact match
        if location in self.valid_locations:
            return True
        
        # Check case-insensitive match
        for valid_loc in self.valid_locations.keys():
            if valid_loc.lower() == location.lower():
                return True
        
        return False
    
    def get_coordinates(self, location: str) -> Optional[Dict[str, float]]:
        """
        Get latitude and longitude for a location
        
        Returns:
        {
            'lat': float,
            'lon': float,
            'found': bool
        }
        """
        # Check exact match
        if location in self.valid_locations:
            coords = self.valid_locations[location]
            return {
                'lat': coords['lat'],
                'lon': coords['lon'],
                'found': True,
                'location': location
            }
        
        # Check case-insensitive match
        for valid_loc, coords in self.valid_locations.items():
            if valid_loc.lower() == location.lower():
                return {
                    'lat': coords['lat'],
                    'lon': coords['lon'],
                    'found': True,
                    'location': valid_loc
                }
        
        return {
            'lat': None,
            'lon': None,
            'found': False,
            'location': location,
            'message': f'Location "{location}" not found in database'
        }
    
    def calculate_distance(self, loc1: str, loc2: str) -> Optional[Dict[str, Any]]:
        """
        Calculate approximate distance between two locations (in km)
        Using simple Haversine formula
        """
        coords1 = self.get_coordinates(loc1)
        coords2 = self.get_coordinates(loc2)
        
        if not coords1['found'] or not coords2['found']:
            return {
                'distance': None,
                'error': 'One or both locations not found'
            }
        
        # Simplified distance calculation
        # In production, use proper Haversine formula
        lat_diff = abs(coords1['lat'] - coords2['lat'])
        lon_diff = abs(coords1['lon'] - coords2['lon'])
        
        # Approximate km per degree
        km_per_degree = 111
        distance = ((lat_diff ** 2 + lon_diff ** 2) ** 0.5) * km_per_degree
        
        return {
            'from': loc1,
            'to': loc2,
            'distance_km': round(distance, 2),
            'found': True
        }
    
    def validate_batch(self, locations: list) -> Dict[str, Any]:
        """
        Validate multiple locations
        
        Returns:
        {
            'total': int,
            'valid': int,
            'invalid': int,
            'invalid_locations': []
        }
        """
        results = {
            'total': len(locations),
            'valid': 0,
            'invalid': 0,
            'invalid_locations': []
        }
        
        for loc in locations:
            if self.validate(loc):
                results['valid'] += 1
            else:
                results['invalid'] += 1
                results['invalid_locations'].append(loc)
        
        return results
