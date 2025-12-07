"""
Keyword extraction for generating Alibaba search queries.
Extracts the most significant terms from Amazon product titles.
"""

import re
from typing import List, Optional

# Maximum query length for Alibaba API
MAX_QUERY_LENGTH = 50

# Common filler words to remove (low value for matching)
STOPWORDS = {
    # Articles and prepositions
    "a", "an", "the", "for", "with", "and", "or", "of", "to", "in", "on", "at", "by",
    # Common product description words
    "new", "best", "top", "great", "good", "quality", "premium", "professional",
    "perfect", "ideal", "suitable", "compatible", "included", "includes", "including",
    # Size/quantity words (keep the numbers though)
    "pack", "set", "kit", "piece", "pieces", "pcs",
    # Other low-value words
    "use", "used", "using", "easy", "free", "gift", "sale", "hot", "latest",
    "upgrade", "upgraded", "version", "edition", "style", "design", "type",
}


def extract_keywords(
    title: str,
    brand: Optional[str] = None,
    max_length: int = MAX_QUERY_LENGTH
) -> str:
    """
    Extract the most significant keywords from an Amazon product title.
    
    Strategy:
    1. Include brand if available (high priority)
    2. Extract product type and key specs
    3. Remove filler/stopwords
    4. Truncate to max_length
    
    Args:
        title: Amazon product title
        brand: Optional brand name (prioritized if provided)
        max_length: Maximum length of output query (default 50)
    
    Returns:
        Search query string, max 50 characters
    """
    # Normalize the title
    title = title.strip()
    
    # Extract words, keeping alphanumeric and some special chars
    # This preserves model numbers like "5050", "RGB", "1080P"
    words = re.findall(r'[A-Za-z0-9]+(?:\.[0-9]+)?', title)
    
    # Filter out stopwords (case-insensitive)
    filtered_words = [w for w in words if w.lower() not in STOPWORDS]
    
    # Build the query, prioritizing brand
    query_parts = []
    
    # Add brand first if provided and not already in title
    if brand:
        brand_clean = brand.strip()
        # Check if brand is already at the start
        if not any(w.lower() == brand_clean.lower() for w in filtered_words[:3]):
            query_parts.append(brand_clean)
    
    # Add remaining keywords
    query_parts.extend(filtered_words)
    
    # Build query string, respecting max length
    query = ""
    for word in query_parts:
        candidate = f"{query} {word}".strip() if query else word
        if len(candidate) <= max_length:
            query = candidate
        else:
            # Stop adding words once we exceed the limit
            break
    
    return query


def extract_keywords_simple(title: str, max_length: int = MAX_QUERY_LENGTH) -> str:
    """
    Simple keyword extraction - just takes the first N characters.
    Useful as a baseline comparison.
    
    Args:
        title: Amazon product title
        max_length: Maximum length of output query
    
    Returns:
        Truncated title
    """
    # Clean up and truncate
    title = title.strip()
    if len(title) <= max_length:
        return title
    
    # Try to break at a word boundary
    truncated = title[:max_length]
    last_space = truncated.rfind(' ')
    if last_space > max_length // 2:  # Only break if we keep at least half
        return truncated[:last_space]
    return truncated


def test_keyword_extractor():
    """Test the keyword extractor with sample Amazon titles."""
    import os
    import sys
    
    # Add project root to path
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    
    from src.data.amazon_loader import load_amazon_products
    
    print("=" * 60)
    print("Testing Keyword Extractor")
    print("=" * 60)
    
    file_path = os.path.join(project_root, "amazon_items.json")
    
    print("\nExtracting keywords from first 5 products:\n")
    print("-" * 60)
    
    for i, product in enumerate(load_amazon_products(file_path, limit=5), 1):
        print(f"\n{i}. Original title:")
        print(f"   {product.title[:80]}...")
        print(f"   Brand: {product.brand}")
        
        # Extract keywords
        query = extract_keywords(product.title, product.brand)
        simple_query = extract_keywords_simple(product.title)
        
        print(f"\n   Smart extraction ({len(query)} chars):")
        print(f"   '{query}'")
        
        print(f"\n   Simple truncation ({len(simple_query)} chars):")
        print(f"   '{simple_query}'")
        
        print("-" * 60)
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_keyword_extractor()

