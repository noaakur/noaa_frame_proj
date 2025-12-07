"""
Amazon product data loader.
"""

import json
from typing import Dict, Iterator, Optional
from dataclasses import dataclass


@dataclass
class AmazonProduct:
    """Represents an Amazon product."""
    asin: str
    title: str
    description: str
    price: Optional[str]
    categories: list
    brand: Optional[str]
    url: str
    
    @classmethod
    def from_dict(cls, asin: str, data: dict) -> "AmazonProduct":
        """Create an AmazonProduct from raw JSON data."""
        details = data.get("details", {})
        return cls(
            asin=asin,
            title=data.get("title", ""),
            description=data.get("description", ""),
            price=data.get("price"),
            categories=data.get("catagories", []),  # Note: typo in source data
            brand=details.get("Brand"),
            url=data.get("url", ""),
        )


def load_amazon_products(file_path: str, limit: Optional[int] = None) -> Iterator[AmazonProduct]:
    """
    Load Amazon products from JSON file.
    
    Args:
        file_path: Path to amazon_items.json
        limit: Optional limit on number of products to load (for testing)
    
    Yields:
        AmazonProduct objects
    """
    with open(file_path, "r", encoding="utf-8") as f:
        items_dict = json.load(f)
    
    count = 0
    for asin, item_data in items_dict.items():
        if limit is not None and count >= limit:
            break
        yield AmazonProduct.from_dict(asin, item_data)
        count += 1


def count_amazon_products(file_path: str) -> int:
    """Count total number of products in the JSON file."""
    with open(file_path, "r", encoding="utf-8") as f:
        items_dict = json.load(f)
    return len(items_dict)


def test_amazon_loader():
    """Test the Amazon loader with the sample data."""
    import os
    
    # Find the amazon_items.json file (relative to project root)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))
    file_path = os.path.join(project_root, "amazon_items.json")
    
    print("=" * 50)
    print("Testing Amazon Loader")
    print("=" * 50)
    print(f"\nFile: {file_path}")
    
    # Test count
    total = count_amazon_products(file_path)
    print(f"Total products in file: {total}")
    
    # Test loading with limit
    print("\n" + "-" * 40)
    print("Loading first 3 products:")
    print("-" * 40)
    
    for i, product in enumerate(load_amazon_products(file_path, limit=3), 1):
        print(f"\n{i}. ASIN: {product.asin}")
        print(f"   Brand: {product.brand}")
        print(f"   Title: {product.title[:70]}...")
        print(f"   Price: ${product.price}")
        print(f"   Categories: {' > '.join(product.categories[:3])}")
    
    print("\n" + "=" * 50)
    print("Test complete!")
    print("=" * 50)


if __name__ == "__main__":
    test_amazon_loader()
