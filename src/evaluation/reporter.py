"""
Reporter for generating output files (JSON and CSV).
"""

import json
import csv
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

from src.matchers.base_matcher import MatchResult
from src.evaluation.metrics import MatchingMetrics


@dataclass
class ProductMatchReport:
    """Report for a single Amazon product's matching results."""
    amazon_asin: str
    amazon_title: str
    amazon_brand: Optional[str]
    search_query: str
    alibaba_results_count: int
    best_match_id: Optional[str]
    best_match_title: Optional[str]
    best_match_score: float
    is_match: bool
    matcher_name: str


class Reporter:
    """Generates reports in JSON and CSV formats."""
    
    def __init__(self, output_dir: str = "experiments"):
        """
        Initialize the reporter.
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        self.reports: List[ProductMatchReport] = []
        self.metrics: Optional[MatchingMetrics] = None
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
    
    def add_report(self, report: ProductMatchReport):
        """Add a product match report."""
        self.reports.append(report)
    
    def set_metrics(self, metrics: MatchingMetrics):
        """Set the aggregated metrics."""
        self.metrics = metrics
    
    def _generate_filename(self, matcher_name: str, extension: str) -> str:
        """Generate a timestamped filename."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(self.output_dir, f"results_{matcher_name}_{timestamp}.{extension}")
    
    def save_json(self, filename: Optional[str] = None) -> str:
        """
        Save results to JSON file.
        
        Args:
            filename: Optional custom filename
        
        Returns:
            Path to saved file
        """
        if filename is None:
            matcher_name = self.metrics.matcher_name if self.metrics else "unknown"
            filename = self._generate_filename(matcher_name, "json")
        
        data = {
            "generated_at": datetime.now().isoformat(),
            "metrics": self.metrics.to_dict() if self.metrics else None,
            "matches": [
                {
                    "amazon_asin": r.amazon_asin,
                    "amazon_title": r.amazon_title,
                    "amazon_brand": r.amazon_brand,
                    "search_query": r.search_query,
                    "alibaba_results_count": r.alibaba_results_count,
                    "best_match": {
                        "id": r.best_match_id,
                        "title": r.best_match_title,
                        "score": round(r.best_match_score, 4),
                        "is_match": r.is_match,
                    } if r.best_match_id else None,
                    "matcher": r.matcher_name,
                }
                for r in self.reports
            ]
        }
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return filename
    
    def save_csv(self, filename: Optional[str] = None) -> str:
        """
        Save results to CSV file.
        
        Args:
            filename: Optional custom filename
        
        Returns:
            Path to saved file
        """
        if filename is None:
            matcher_name = self.metrics.matcher_name if self.metrics else "unknown"
            filename = self._generate_filename(matcher_name, "csv")
        
        fieldnames = [
            "amazon_asin",
            "amazon_title",
            "amazon_brand",
            "search_query",
            "alibaba_results_count",
            "best_match_id",
            "best_match_title",
            "best_match_score",
            "is_match",
            "matcher_name",
        ]
        
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for report in self.reports:
                writer.writerow({
                    "amazon_asin": report.amazon_asin,
                    "amazon_title": report.amazon_title,
                    "amazon_brand": report.amazon_brand or "",
                    "search_query": report.search_query,
                    "alibaba_results_count": report.alibaba_results_count,
                    "best_match_id": report.best_match_id or "",
                    "best_match_title": report.best_match_title or "",
                    "best_match_score": round(report.best_match_score, 4),
                    "is_match": report.is_match,
                    "matcher_name": report.matcher_name,
                })
        
        return filename
    
    def save_all(self) -> Dict[str, str]:
        """
        Save both JSON and CSV reports.
        
        Returns:
            Dict with paths to saved files
        """
        return {
            "json": self.save_json(),
            "csv": self.save_csv(),
        }
    
    def print_top_matches(self, n: int = 10):
        """Print the top N matches by score."""
        sorted_reports = sorted(
            [r for r in self.reports if r.best_match_id],
            key=lambda r: r.best_match_score,
            reverse=True
        )
        
        print(f"\nTop {n} Matches:")
        print("-" * 80)
        
        for i, report in enumerate(sorted_reports[:n], 1):
            print(f"\n{i}. Score: {report.best_match_score:.3f}")
            print(f"   Amazon: {report.amazon_title[:60]}...")
            print(f"   Alibaba: {report.best_match_title[:60]}...")
    
    def print_no_matches(self, n: int = 5):
        """Print products with no matches found."""
        no_match_reports = [r for r in self.reports if not r.is_match]
        
        print(f"\nProducts Without Good Matches ({len(no_match_reports)} total):")
        print("-" * 80)
        
        for i, report in enumerate(no_match_reports[:n], 1):
            print(f"\n{i}. {report.amazon_title[:70]}...")
            print(f"   Best score: {report.best_match_score:.3f}")
            if report.best_match_title:
                print(f"   Closest: {report.best_match_title[:60]}...")

