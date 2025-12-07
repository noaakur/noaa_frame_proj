"""
Base class for matching algorithms.
All matchers should inherit from this class.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class MatchResult:
    """Result of a matching operation."""
    amazon_title: str
    alibaba_title: str
    alibaba_id: str
    score: float
    matcher_name: str
    
    def is_match(self, threshold: float) -> bool:
        """Check if this result meets the match threshold."""
        return self.score >= threshold


class BaseMatcher(ABC):
    """
    Abstract base class for product matching algorithms.
    
    To create a new matcher:
    1. Inherit from BaseMatcher
    2. Implement the score() method
    3. Set a descriptive name
    """
    
    name: str = "base"
    
    @abstractmethod
    def score(self, amazon_title: str, alibaba_title: str) -> float:
        """
        Calculate similarity score between an Amazon title and Alibaba title.
        
        Args:
            amazon_title: The Amazon product title
            alibaba_title: The Alibaba product title
        
        Returns:
            Confidence score between 0.0 (no match) and 1.0 (perfect match)
        """
        raise NotImplementedError
    
    def find_best_match(
        self, 
        amazon_title: str, 
        alibaba_results: dict,
        threshold: float = 0.0
    ) -> Optional[MatchResult]:
        """
        Find the best matching Alibaba product for an Amazon product.
        
        Args:
            amazon_title: The Amazon product title
            alibaba_results: Dict of {alibaba_id: alibaba_title}
            threshold: Minimum score to consider a match
        
        Returns:
            MatchResult for the best match, or None if no match above threshold
        """
        best_result = None
        best_score = threshold
        
        for alibaba_id, alibaba_title in alibaba_results.items():
            score = self.score(amazon_title, alibaba_title)
            if score > best_score:
                best_score = score
                best_result = MatchResult(
                    amazon_title=amazon_title,
                    alibaba_title=alibaba_title,
                    alibaba_id=alibaba_id,
                    score=score,
                    matcher_name=self.name
                )
        
        return best_result
    
    def score_all(
        self,
        amazon_title: str,
        alibaba_results: dict
    ) -> list:
        """
        Score all Alibaba results against an Amazon product.
        
        Args:
            amazon_title: The Amazon product title
            alibaba_results: Dict of {alibaba_id: alibaba_title}
        
        Returns:
            List of MatchResult objects, sorted by score (highest first)
        """
        results = []
        for alibaba_id, alibaba_title in alibaba_results.items():
            score = self.score(amazon_title, alibaba_title)
            results.append(MatchResult(
                amazon_title=amazon_title,
                alibaba_title=alibaba_title,
                alibaba_id=alibaba_id,
                score=score,
                matcher_name=self.name
            ))
        
        return sorted(results, key=lambda r: r.score, reverse=True)

