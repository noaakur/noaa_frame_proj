"""
Metrics for evaluating matching results.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any
from statistics import mean, median, stdev

from src.matchers.base_matcher import MatchResult


@dataclass
class MatchingMetrics:
    """Aggregated metrics for a matching run."""
    
    # Configuration
    matcher_name: str
    threshold: float
    total_products: int
    
    # Match counts
    products_with_matches: int = 0
    products_without_matches: int = 0
    total_alibaba_results: int = 0
    
    # Score statistics
    all_scores: List[float] = field(default_factory=list)
    match_scores: List[float] = field(default_factory=list)  # Scores above threshold
    
    @property
    def match_rate(self) -> float:
        """Percentage of products that found a match."""
        if self.total_products == 0:
            return 0.0
        return self.products_with_matches / self.total_products
    
    @property
    def avg_score(self) -> float:
        """Average score across all best matches."""
        return mean(self.all_scores) if self.all_scores else 0.0
    
    @property
    def median_score(self) -> float:
        """Median score across all best matches."""
        return median(self.all_scores) if self.all_scores else 0.0
    
    @property
    def std_score(self) -> float:
        """Standard deviation of scores."""
        if len(self.all_scores) < 2:
            return 0.0
        return stdev(self.all_scores)
    
    @property
    def avg_match_score(self) -> float:
        """Average score for matches above threshold."""
        return mean(self.match_scores) if self.match_scores else 0.0
    
    def score_distribution(self, bins: int = 10) -> Dict[str, int]:
        """
        Get distribution of scores in bins.
        
        Returns:
            Dict mapping bin ranges to counts, e.g., {"0.0-0.1": 5, "0.1-0.2": 10, ...}
        """
        distribution = {}
        bin_size = 1.0 / bins
        
        for i in range(bins):
            low = i * bin_size
            high = (i + 1) * bin_size
            key = f"{low:.1f}-{high:.1f}"
            distribution[key] = sum(1 for s in self.all_scores if low <= s < high)
        
        # Handle edge case for score = 1.0
        last_key = f"{1.0 - bin_size:.1f}-1.0"
        distribution[last_key] += sum(1 for s in self.all_scores if s == 1.0)
        
        return distribution
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary for JSON serialization."""
        return {
            "config": {
                "matcher_name": self.matcher_name,
                "threshold": self.threshold,
                "total_products": self.total_products,
            },
            "counts": {
                "products_with_matches": self.products_with_matches,
                "products_without_matches": self.products_without_matches,
                "total_alibaba_results_found": self.total_alibaba_results,
            },
            "rates": {
                "match_rate": round(self.match_rate, 4),
                "match_rate_percent": f"{self.match_rate * 100:.1f}%",
            },
            "scores": {
                "avg_score": round(self.avg_score, 4),
                "median_score": round(self.median_score, 4),
                "std_score": round(self.std_score, 4),
                "avg_match_score": round(self.avg_match_score, 4),
                "min_score": round(min(self.all_scores), 4) if self.all_scores else 0,
                "max_score": round(max(self.all_scores), 4) if self.all_scores else 0,
            },
            "score_distribution": self.score_distribution(),
        }
    
    def print_summary(self):
        """Print a human-readable summary of metrics."""
        print("\n" + "=" * 60)
        print(f"MATCHING RESULTS - {self.matcher_name.upper()}")
        print("=" * 60)
        
        print(f"\nConfiguration:")
        print(f"  Matcher:    {self.matcher_name}")
        print(f"  Threshold:  {self.threshold}")
        print(f"  Products:   {self.total_products}")
        
        print(f"\nMatch Counts:")
        print(f"  With matches:     {self.products_with_matches}")
        print(f"  Without matches:  {self.products_without_matches}")
        print(f"  Match rate:       {self.match_rate * 100:.1f}%")
        
        print(f"\nScore Statistics:")
        print(f"  Average:  {self.avg_score:.3f}")
        print(f"  Median:   {self.median_score:.3f}")
        print(f"  Std Dev:  {self.std_score:.3f}")
        print(f"  Range:    {min(self.all_scores):.3f} - {max(self.all_scores):.3f}" if self.all_scores else "  Range:    N/A")
        
        print(f"\nScore Distribution:")
        dist = self.score_distribution()
        for range_str, count in dist.items():
            bar = "█" * (count * 40 // max(dist.values())) if dist.values() and max(dist.values()) > 0 else ""
            print(f"  {range_str}: {count:3d} {bar}")
        
        print("=" * 60)


class MetricsCollector:
    """Collects metrics during a matching run."""
    
    def __init__(self, matcher_name: str, threshold: float, total_products: int):
        self.metrics = MatchingMetrics(
            matcher_name=matcher_name,
            threshold=threshold,
            total_products=total_products
        )
    
    def record_result(self, best_match: MatchResult = None, alibaba_count: int = 0):
        """
        Record the result for one product.
        
        Args:
            best_match: The best match found (or None if no Alibaba results)
            alibaba_count: Number of Alibaba results searched
        """
        self.metrics.total_alibaba_results += alibaba_count
        
        if best_match is None:
            self.metrics.products_without_matches += 1
            return
        
        self.metrics.all_scores.append(best_match.score)
        
        if best_match.score >= self.metrics.threshold:
            self.metrics.products_with_matches += 1
            self.metrics.match_scores.append(best_match.score)
        else:
            self.metrics.products_without_matches += 1
    
    def get_metrics(self) -> MatchingMetrics:
        """Get the collected metrics."""
        return self.metrics

