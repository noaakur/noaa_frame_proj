# Matching algorithms

from .base_matcher import BaseMatcher, MatchResult
from .word_overlap import WordOverlapMatcher
from .weighted_matcher import WeightedMatcher

# Registry of available matchers
MATCHERS = {
    "word_overlap": WordOverlapMatcher,
    "weighted": WeightedMatcher,
}


def get_matcher(name: str) -> BaseMatcher:
    """
    Get a matcher by name.
    
    Args:
        name: Matcher name ("word_overlap" or "weighted")
    
    Returns:
        Matcher instance
    
    Raises:
        ValueError: If matcher name is not recognized
    """
    if name not in MATCHERS:
        raise ValueError(f"Unknown matcher: {name}. Available: {list(MATCHERS.keys())}")
    return MATCHERS[name]()


__all__ = [
    "BaseMatcher",
    "MatchResult",
    "WordOverlapMatcher",
    "WeightedMatcher",
    "MATCHERS",
    "get_matcher",
]
