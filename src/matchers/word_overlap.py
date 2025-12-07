"""
Word Overlap Matcher - Uses Jaccard similarity.
Calculates the ratio of shared words between two titles.
"""

import re
from typing import Set

from .base_matcher import BaseMatcher


class WordOverlapMatcher(BaseMatcher):
    """
    Matcher using Jaccard similarity (word overlap).
    
    Score = |intersection| / |union| of words in both titles.
    """
    
    name = "word_overlap"
    
    def __init__(self, case_sensitive: bool = False):
        """
        Initialize the matcher.
        
        Args:
            case_sensitive: Whether to do case-sensitive comparison
        """
        self.case_sensitive = case_sensitive
    
    def _tokenize(self, text: str) -> Set[str]:
        """Extract words from text."""
        # Extract alphanumeric words
        words = re.findall(r'[A-Za-z0-9]+', text)
        
        if not self.case_sensitive:
            words = [w.lower() for w in words]
        
        return set(words)
    
    def score(self, amazon_title: str, alibaba_title: str) -> float:
        """
        Calculate Jaccard similarity between two titles.
        
        Args:
            amazon_title: The Amazon product title
            alibaba_title: The Alibaba product title
        
        Returns:
            Jaccard similarity score (0.0 to 1.0)
        """
        amazon_words = self._tokenize(amazon_title)
        alibaba_words = self._tokenize(alibaba_title)
        
        if not amazon_words or not alibaba_words:
            return 0.0
        
        intersection = amazon_words & alibaba_words
        union = amazon_words | alibaba_words
        
        return len(intersection) / len(union)


def test_word_overlap_matcher():
    """Test the word overlap matcher."""
    print("=" * 60)
    print("Testing Word Overlap Matcher")
    print("=" * 60)
    
    matcher = WordOverlapMatcher()
    
    # Test cases
    test_cases = [
        (
            "Led Strip Lights 32.8ft GOADROM IP65 Waterproof",
            "GOADROM LED Strip Light 32.8ft IP65 Waterproof RGB",
            "Similar products"
        ),
        (
            "Led Strip Lights RGB 5050",
            "COB LED Strip Light RGB 5050 SMD",
            "Partial match"
        ),
        (
            "Wireless Security Camera 1080P",
            "LED Strip Lights RGB",
            "Different products"
        ),
        (
            "3D Printer Creality Ender 3",
            "Creality Ender 3 Pro 3D Printer",
            "Same product different order"
        ),
    ]
    
    for amazon, alibaba, description in test_cases:
        score = matcher.score(amazon, alibaba)
        print(f"\n{description}:")
        print(f"  Amazon:  '{amazon}'")
        print(f"  Alibaba: '{alibaba}'")
        print(f"  Score:   {score:.3f}")
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_word_overlap_matcher()

