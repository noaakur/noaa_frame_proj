"""
Weighted Matcher - Assigns different weights to different word types.
Prioritizes: Brand > Product Type > Specs > Generic words.
"""

import re
from typing import Set, Dict, Optional

from .base_matcher import BaseMatcher


# Common product type keywords (medium-high value)
PRODUCT_KEYWORDS = {
    # Electronics
    "led", "light", "lights", "strip", "camera", "wifi", "wireless", "bluetooth",
    "speaker", "headphone", "headphones", "earbuds", "charger", "cable", "adapter",
    "battery", "power", "usb", "hdmi", "monitor", "keyboard", "mouse", "printer",
    # Home
    "pillow", "blanket", "mattress", "lamp", "fan", "heater", "cooler", "vacuum",
    "filter", "purifier", "humidifier", "dehumidifier",
    # General
    "bag", "case", "cover", "stand", "holder", "mount", "rack", "shelf", "organizer",
}

# Spec patterns (numbers, model codes - medium value)
SPEC_PATTERN = re.compile(r'\b[0-9]+(?:\.[0-9]+)?(?:ft|m|mm|cm|in|inch|inches|w|v|mah|hz|gb|tb|mb|led|leds|p)?\b', re.IGNORECASE)
MODEL_PATTERN = re.compile(r'\b[A-Z]{1,3}[0-9]{2,5}[A-Z]?\b', re.IGNORECASE)  # e.g., RGB, 5050, IP65, 1080P

# Low value words to ignore
LOW_VALUE_WORDS = {
    "a", "an", "the", "for", "with", "and", "or", "of", "to", "in", "on", "at", "by",
    "new", "best", "top", "quality", "premium", "professional", "great", "good",
    "perfect", "ideal", "suitable", "compatible", "color", "changing", "multi",
}


class WeightedMatcher(BaseMatcher):
    """
    Matcher that assigns different weights to different word types.
    
    Weights:
    - Brand matches: 3.0
    - Product type keywords: 2.0
    - Specs/model numbers: 1.5
    - Other words: 1.0
    - Low value words: 0.0 (ignored)
    """
    
    name = "weighted"
    
    def __init__(
        self,
        brand_weight: float = 3.0,
        product_weight: float = 2.0,
        spec_weight: float = 1.5,
        default_weight: float = 1.0,
        brand: Optional[str] = None
    ):
        """
        Initialize the weighted matcher.
        
        Args:
            brand_weight: Weight for brand name matches
            product_weight: Weight for product type keywords
            spec_weight: Weight for specs and model numbers
            default_weight: Weight for other words
            brand: Optional brand name to look for
        """
        self.brand_weight = brand_weight
        self.product_weight = product_weight
        self.spec_weight = spec_weight
        self.default_weight = default_weight
        self.brand = brand.lower() if brand else None
    
    def set_brand(self, brand: Optional[str]):
        """Set the brand to look for in matches."""
        self.brand = brand.lower() if brand else None
    
    def _get_word_weight(self, word: str) -> float:
        """Get the weight for a specific word."""
        word_lower = word.lower()
        
        # Check if it's a low value word
        if word_lower in LOW_VALUE_WORDS:
            return 0.0
        
        # Check if it's the brand
        if self.brand and word_lower == self.brand:
            return self.brand_weight
        
        # Check if it's a product keyword
        if word_lower in PRODUCT_KEYWORDS:
            return self.product_weight
        
        # Check if it's a spec or model number
        if SPEC_PATTERN.match(word) or MODEL_PATTERN.match(word):
            return self.spec_weight
        
        return self.default_weight
    
    def _tokenize(self, text: str) -> Dict[str, float]:
        """Extract words and their weights from text."""
        words = re.findall(r'[A-Za-z0-9]+', text)
        word_weights = {}
        
        for word in words:
            word_lower = word.lower()
            weight = self._get_word_weight(word)
            if weight > 0:
                # Keep the highest weight if word appears multiple times
                word_weights[word_lower] = max(word_weights.get(word_lower, 0), weight)
        
        return word_weights
    
    def score(self, amazon_title: str, alibaba_title: str) -> float:
        """
        Calculate weighted similarity between two titles.
        
        Args:
            amazon_title: The Amazon product title
            alibaba_title: The Alibaba product title
        
        Returns:
            Weighted similarity score (0.0 to 1.0)
        """
        amazon_words = self._tokenize(amazon_title)
        alibaba_words = self._tokenize(alibaba_title)
        
        if not amazon_words or not alibaba_words:
            return 0.0
        
        # Find common words
        common_words = set(amazon_words.keys()) & set(alibaba_words.keys())
        
        if not common_words:
            return 0.0
        
        # Calculate weighted score
        # Score = sum of weights for matching words / sum of weights for all amazon words
        match_weight = sum(amazon_words[w] for w in common_words)
        total_weight = sum(amazon_words.values())
        
        return match_weight / total_weight if total_weight > 0 else 0.0


def test_weighted_matcher():
    """Test the weighted matcher."""
    print("=" * 60)
    print("Testing Weighted Matcher")
    print("=" * 60)
    
    # Test cases
    test_cases = [
        (
            "Led Strip Lights 32.8ft GOADROM IP65 Waterproof",
            "GOADROM LED Strip Light 32.8ft IP65 Waterproof RGB",
            "GOADROM",
            "Same brand, similar specs"
        ),
        (
            "Led Strip Lights RGB 5050",
            "LED Strip Light RGB 5050 SMD COB",
            None,
            "No brand, matching specs"
        ),
        (
            "Wireless Security Camera 1080P KAMTRON",
            "KAMTRON WiFi Camera 1080P HD",
            "KAMTRON",
            "Brand match with specs"
        ),
        (
            "Wireless Security Camera 1080P",
            "LED Strip Lights RGB",
            None,
            "Different products entirely"
        ),
    ]
    
    for amazon, alibaba, brand, description in test_cases:
        matcher = WeightedMatcher(brand=brand)
        score = matcher.score(amazon, alibaba)
        
        print(f"\n{description}:")
        print(f"  Amazon:  '{amazon}'")
        print(f"  Alibaba: '{alibaba}'")
        print(f"  Brand:   {brand}")
        print(f"  Score:   {score:.3f}")
    
    # Compare with word overlap
    print("\n" + "-" * 60)
    print("Comparison with Word Overlap Matcher:")
    print("-" * 60)
    
    from .word_overlap import WordOverlapMatcher
    
    amazon = "Led Strip Lights 32.8ft GOADROM IP65 Waterproof"
    alibaba = "GOADROM LED Strip Light 32.8ft IP65 Waterproof RGB"
    
    word_matcher = WordOverlapMatcher()
    weighted_matcher = WeightedMatcher(brand="GOADROM")
    
    print(f"\n  Amazon:  '{amazon}'")
    print(f"  Alibaba: '{alibaba}'")
    print(f"  Word Overlap Score:  {word_matcher.score(amazon, alibaba):.3f}")
    print(f"  Weighted Score:      {weighted_matcher.score(amazon, alibaba):.3f}")
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_weighted_matcher()

