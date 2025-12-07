"""
Pipeline for running product matching.
Orchestrates: load data → generate query → search Alibaba → score matches → report.
"""

from typing import Optional, List

from src.data import AmazonProduct, load_amazon_products, count_amazon_products, AlibabaClient
from src.query import extract_keywords
from src.matchers import BaseMatcher, get_matcher, MATCHERS
from src.matchers.weighted_matcher import WeightedMatcher
from src.evaluation import MetricsCollector, Reporter, ProductMatchReport


class MatchingPipeline:
    """
    Pipeline for matching Amazon products to Alibaba products.
    """
    
    def __init__(
        self,
        matcher_name: str = "word_overlap",
        threshold: float = 0.5,
        amazon_file: str = "amazon_items.json",
    ):
        """
        Initialize the pipeline.
        
        Args:
            matcher_name: Name of matcher to use ("word_overlap" or "weighted")
            threshold: Minimum score to consider a match
            amazon_file: Path to Amazon items JSON file
        """
        self.matcher_name = matcher_name
        self.threshold = threshold
        self.amazon_file = amazon_file
        
        # Initialize components
        self.matcher = get_matcher(matcher_name)
        self.alibaba_client = AlibabaClient()
        self.reporter = Reporter()
    
    def run(self, limit: Optional[int] = None, verbose: bool = True) -> Reporter:
        """
        Run the matching pipeline.
        
        Args:
            limit: Optional limit on number of products to process
            verbose: Whether to print progress
        
        Returns:
            Reporter with all results
        """
        # Count total products
        total = count_amazon_products(self.amazon_file)
        if limit:
            total = min(total, limit)
        
        if verbose:
            print(f"\n{'=' * 60}")
            print(f"Running Matching Pipeline")
            print(f"{'=' * 60}")
            print(f"Matcher:    {self.matcher_name}")
            print(f"Threshold:  {self.threshold}")
            print(f"Products:   {total}")
            print(f"{'=' * 60}\n")
        
        # Initialize metrics collector
        metrics_collector = MetricsCollector(
            matcher_name=self.matcher_name,
            threshold=self.threshold,
            total_products=total
        )
        
        # Process each product
        for i, product in enumerate(load_amazon_products(self.amazon_file, limit=limit), 1):
            if verbose:
                print(f"Processing {i}/{total}: {product.title[:50]}...")
            
            # Generate search query
            query = extract_keywords(product.title, product.brand)
            
            # Set brand for weighted matcher
            if isinstance(self.matcher, WeightedMatcher) and product.brand:
                self.matcher.set_brand(product.brand)
            
            # Search Alibaba
            alibaba_results = self.alibaba_client.search_raw(query)
            
            # Find best match
            best_match = None
            if alibaba_results:
                best_match = self.matcher.find_best_match(
                    product.title,
                    alibaba_results,
                    threshold=0.0  # Get best match regardless of threshold for reporting
                )
            
            # Record metrics
            metrics_collector.record_result(best_match, len(alibaba_results))
            
            # Create report
            report = ProductMatchReport(
                amazon_asin=product.asin,
                amazon_title=product.title,
                amazon_brand=product.brand,
                search_query=query,
                alibaba_results_count=len(alibaba_results),
                best_match_id=best_match.alibaba_id if best_match else None,
                best_match_title=best_match.alibaba_title if best_match else None,
                best_match_score=best_match.score if best_match else 0.0,
                is_match=best_match.is_match(self.threshold) if best_match else False,
                matcher_name=self.matcher_name,
            )
            self.reporter.add_report(report)
        
        # Finalize
        self.reporter.set_metrics(metrics_collector.get_metrics())
        
        if verbose:
            metrics_collector.get_metrics().print_summary()
        
        return self.reporter


def run_comparison(
    amazon_file: str = "amazon_items.json",
    threshold: float = 0.5,
    limit: Optional[int] = None,
    verbose: bool = True
) -> List[Reporter]:
    """
    Run all matchers and compare results.
    
    Args:
        amazon_file: Path to Amazon items JSON file
        threshold: Minimum score to consider a match
        limit: Optional limit on number of products
        verbose: Whether to print progress
    
    Returns:
        List of Reporters, one per matcher
    """
    reporters = []
    
    for matcher_name in MATCHERS.keys():
        if verbose:
            print(f"\n{'#' * 60}")
            print(f"# Running matcher: {matcher_name}")
            print(f"{'#' * 60}")
        
        pipeline = MatchingPipeline(
            matcher_name=matcher_name,
            threshold=threshold,
            amazon_file=amazon_file,
        )
        
        reporter = pipeline.run(limit=limit, verbose=verbose)
        reporters.append(reporter)
    
    # Print comparison summary
    if verbose:
        print(f"\n{'=' * 60}")
        print("COMPARISON SUMMARY")
        print(f"{'=' * 60}")
        
        for reporter in reporters:
            m = reporter.metrics
            print(f"\n{m.matcher_name}:")
            print(f"  Match rate: {m.match_rate * 100:.1f}%")
            print(f"  Avg score:  {m.avg_score:.3f}")
    
    return reporters

