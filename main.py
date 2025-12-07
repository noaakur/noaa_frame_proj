#!/usr/bin/env python3
"""
Product Matching CLI - Match Amazon products to Alibaba products.

Usage:
    python main.py --matcher word_overlap --limit 10
    python main.py --matcher weighted --threshold 0.6
    python main.py --compare-all --limit 20
"""

import argparse
import sys

from src.pipeline import MatchingPipeline, run_comparison
from src.matchers import MATCHERS
import config


def main():
    parser = argparse.ArgumentParser(
        description="Match Amazon products to Alibaba products",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --matcher word_overlap --limit 10
  python main.py --matcher weighted --threshold 0.6
  python main.py --compare-all --limit 20
        """
    )
    
    parser.add_argument(
        "--matcher",
        type=str,
        choices=list(MATCHERS.keys()),
        default=config.DEFAULT_MATCHER,
        help=f"Matching algorithm to use (default: {config.DEFAULT_MATCHER})"
    )
    
    parser.add_argument(
        "--threshold",
        type=float,
        default=config.MATCH_THRESHOLD,
        help=f"Minimum score to consider a match (default: {config.MATCH_THRESHOLD})"
    )
    
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of products to process (for testing)"
    )
    
    parser.add_argument(
        "--compare-all",
        action="store_true",
        help="Run all matchers and compare results"
    )
    
    parser.add_argument(
        "--amazon-file",
        type=str,
        default=config.AMAZON_ITEMS_PATH,
        help=f"Path to Amazon items JSON (default: {config.AMAZON_ITEMS_PATH})"
    )
    
    parser.add_argument(
        "--output-dir",
        type=str,
        default=config.EXPERIMENTS_DIR,
        help=f"Directory for output files (default: {config.EXPERIMENTS_DIR})"
    )
    
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Don't save results to files"
    )
    
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Minimal output"
    )
    
    args = parser.parse_args()
    
    verbose = not args.quiet
    
    try:
        if args.compare_all:
            # Run all matchers
            reporters = run_comparison(
                amazon_file=args.amazon_file,
                threshold=args.threshold,
                limit=args.limit,
                verbose=verbose
            )
            
            # Save results
            if not args.no_save:
                for reporter in reporters:
                    files = reporter.save_all()
                    if verbose:
                        print(f"\nSaved: {files['json']}")
                        print(f"Saved: {files['csv']}")
        
        else:
            # Run single matcher
            pipeline = MatchingPipeline(
                matcher_name=args.matcher,
                threshold=args.threshold,
                amazon_file=args.amazon_file,
            )
            
            reporter = pipeline.run(limit=args.limit, verbose=verbose)
            
            # Show top matches
            if verbose:
                reporter.print_top_matches(5)
            
            # Save results
            if not args.no_save:
                files = reporter.save_all()
                if verbose:
                    print(f"\nSaved: {files['json']}")
                    print(f"Saved: {files['csv']}")
        
        return 0
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        return 1
    
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        if verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

