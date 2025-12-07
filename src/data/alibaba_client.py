"""
Alibaba API client wrapper.
Wraps the original alibaba_search.py provided with the assignment.
"""

import os
import sys
from typing import Dict
from dataclasses import dataclass

# Add project root to path to import the original alibaba_search module
_project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from alibaba_search import alibaba_get_search_result_titles


@dataclass
class AlibabaProduct:
    """Represents an Alibaba search result."""
    id: str
    title: str


class AlibabaClient:
    """Client for searching products on Alibaba."""
    
    MAX_QUERY_LENGTH = 50
    
    def search(self, query: str) -> Dict[str, AlibabaProduct]:
        """
        Search Alibaba for products matching the query.
        
        Args:
            query: Search string (will be truncated to 50 chars by underlying API)
        
        Returns:
            Dictionary mapping product ID to AlibabaProduct
        """
        raw_results = alibaba_get_search_result_titles(query)
        
        if not raw_results:
            return {}
        
        return {
            product_id: AlibabaProduct(id=product_id, title=title)
            for product_id, title in raw_results.items()
        }
    
    def search_raw(self, query: str) -> Dict[str, str]:
        """
        Search Alibaba and return raw title strings.
        
        This directly uses the original alibaba_get_search_result_titles() function.
        
        Args:
            query: Search string
        
        Returns:
            Dictionary mapping product ID to title string
        """
        return alibaba_get_search_result_titles(query) or {}


def test_alibaba_client():
    """Test the Alibaba client with a sample search."""
    print("=" * 50)
    print("Testing AlibabaClient")
    print("=" * 50)
    
    client = AlibabaClient()
    
    # Test search
    query = "LED Strip Lights RGB 5050"
    print(f"\nSearching for: '{query}'")
    print("-" * 40)
    
    results = client.search(query)
    
    if results:
        print(f"Found {len(results)} results:\n")
        for i, (product_id, product) in enumerate(results.items(), 1):
            print(f"  {i}. [ID: {product_id}]")
            print(f"     Title: {product.title[:80]}...")
            if i >= 5:  # Show max 5 results
                print(f"\n  ... and {len(results) - 5} more results")
                break
    else:
        print("No results found (or API error)")
    
    print("\n" + "=" * 50)
    print("Test complete!")
    print("=" * 50)


if __name__ == "__main__":
    test_alibaba_client()
