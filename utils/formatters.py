# utils/formatters.py
import re
from typing import List, Dict, Any

def format_ticker(ticker: str) -> str:
    """Format and validate ticker symbol"""
    if not ticker:
        return ""
    
    # Remove spaces and convert to uppercase
    formatted = ticker.strip().upper()
    
    # Remove any non-alphabetic characters
    formatted = re.sub(r'[^A-Z]', '', formatted)
    
    return formatted

def validate_ticker(ticker: str) -> bool:
    """Validate ticker symbol format"""
    if not ticker:
        return False
    
    # Check length (1-5 characters typical for most exchanges)
    if len(ticker) < 1 or len(ticker) > 5:
        return False
    
    # Check for alphabetic characters only
    if not ticker.isalpha():
        return False
    
    return True

def format_currency(amount: float, currency: str = "USD") -> str:
    """Format currency amounts"""
    if amount >= 1e12:
        return f"${amount/1e12:.2f}T"
    elif amount >= 1e9:
        return f"${amount/1e9:.2f}B"
    elif amount >= 1e6:
        return f"${amount/1e6:.2f}M"
    elif amount >= 1e3:
        return f"${amount/1e3:.2f}K"
    else:
        return f"${amount:.2f}"

def format_percentage(value: float, decimal_places: int = 1) -> str:
    """Format percentage values"""
    if value is None or value == 0:
        return "0.0%"
    
    return f"{value * 100:.{decimal_places}f}%"

def format_ratio(value: float, decimal_places: int = 2) -> str:
    """Format ratio values"""
    if value is None:
        return "N/A"
    
    return f"{value:.{decimal_places}f}"

def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."

def clean_financial_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Clean and standardize financial data"""
    cleaned = {}
    
    for key, value in data.items():
        # Handle None values
        if value is None:
            cleaned[key] = 0
            continue
        
        # Handle string numbers
        if isinstance(value, str):
            try:
                # Remove commas and convert to float
                cleaned_value = float(value.replace(',', ''))
                cleaned[key] = cleaned_value
            except (ValueError, AttributeError):
                cleaned[key] = 0
        else:
            cleaned[key] = value
    
    return cleaned

def generate_summary_stats(values: List[float]) -> Dict[str, float]:
    """Generate summary statistics for a list of values"""
    if not values:
        return {}
    
    # Filter out None and zero values
    filtered_values = [v for v in values if v is not None and v != 0]
    
    if not filtered_values:
        return {}
    
    return {
        'mean':
