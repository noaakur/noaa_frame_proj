"""
End-to-end tests for the product matching pipeline.
"""

import sys
import os
import json
import csv
import tempfile
import shutil

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data import load_amazon_products, count_amazon_products
from src.query import extract_keywords
from src.matchers import get_matcher
from src.evaluation import Reporter, ProductMatchReport, MetricsCollector
from src.pipeline import MatchingPipeline


# =============================================================================
# Mock Alibaba Client for Testing
# =============================================================================

class MockAlibabaClient:
    """Mock Alibaba client that returns predictable results."""
    
    def __init__(self):
        # Predefined responses for testing
        self.mock_responses = {
            "led": {
                "mock_id_1": "LED Strip Light RGB 5050 SMD Waterproof",
                "mock_id_2": "LED Light Bulb E27 Warm White",
            },
            "camera": {
                "mock_id_3": "WiFi Security Camera 1080P HD Wireless",
                "mock_id_4": "IP Camera Indoor Home Monitor",
            },
            "printer": {
                "mock_id_5": "Creality Ender 3 Pro 3D Printer",
                "mock_id_6": "3D Printer Filament PLA 1.75mm",
            },
        }
    
    def search_raw(self, query: str):
        """Return mock results based on query keywords."""
        query_lower = query.lower()
        for key, results in self.mock_responses.items():
            if key in query_lower:
                return results
        return {}


# =============================================================================
# Data Loading Tests
# =============================================================================

def test_load_amazon_products():
    """Test that Amazon products load correctly."""
    file_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "amazon_items.json"
    )
    
    products = list(load_amazon_products(file_path, limit=5))
    
    assert len(products) == 5, f"Expected 5 products, got {len(products)}"
    assert products[0].asin is not None
    assert products[0].title is not None
    assert len(products[0].title) > 0
    print(f"✓ test_load_amazon_products (loaded {len(products)} products)")


def test_count_amazon_products():
    """Test product count."""
    file_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "amazon_items.json"
    )
    
    count = count_amazon_products(file_path)
    assert count > 0, "Expected at least some products"
    print(f"✓ test_count_amazon_products (count: {count})")


# =============================================================================
# Query Extraction Tests
# =============================================================================

def test_extract_keywords_max_length():
    """Keywords should not exceed 50 characters."""
    long_title = "This is a very long product title that definitely exceeds fifty characters and should be truncated"
    
    keywords = extract_keywords(long_title)
    
    assert len(keywords) <= 50, f"Keywords too long: {len(keywords)} chars"
    print(f"✓ test_extract_keywords_max_length (length: {len(keywords)})")


def test_extract_keywords_with_brand():
    """Brand should be included in keywords."""
    keywords = extract_keywords("LED Strip Lights RGB", brand="GOADROM")
    
    assert "GOADROM" in keywords, f"Brand not found in: {keywords}"
    print(f"✓ test_extract_keywords_with_brand (keywords: {keywords})")


# =============================================================================
# Pipeline Integration Tests (with Mock)
# =============================================================================

def test_pipeline_with_mock():
    """Test pipeline with mocked Alibaba client."""
    file_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "amazon_items.json"
    )
    
    # Create pipeline
    pipeline = MatchingPipeline(
        matcher_name="word_overlap",
        threshold=0.3,
        amazon_file=file_path,
    )
    
    # Replace Alibaba client with mock
    pipeline.alibaba_client = MockAlibabaClient()
    
    # Run with limit
    reporter = pipeline.run(limit=3, verbose=False)
    
    # Verify results
    assert len(reporter.reports) == 3, f"Expected 3 reports, got {len(reporter.reports)}"
    assert reporter.metrics is not None
    assert reporter.metrics.total_products == 3
    print(f"✓ test_pipeline_with_mock (processed {len(reporter.reports)} products)")


def test_pipeline_metrics():
    """Test that metrics are calculated correctly."""
    file_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "amazon_items.json"
    )
    
    pipeline = MatchingPipeline(
        matcher_name="weighted",
        threshold=0.5,
        amazon_file=file_path,
    )
    pipeline.alibaba_client = MockAlibabaClient()
    
    reporter = pipeline.run(limit=5, verbose=False)
    
    metrics = reporter.metrics
    assert metrics.total_products == 5
    assert 0 <= metrics.match_rate <= 1
    assert metrics.products_with_matches + metrics.products_without_matches == 5
    print(f"✓ test_pipeline_metrics (match rate: {metrics.match_rate:.1%})")


# =============================================================================
# Reporter Tests
# =============================================================================

def test_reporter_json_output():
    """Test JSON output generation."""
    # Create temp directory
    temp_dir = tempfile.mkdtemp()
    
    try:
        reporter = Reporter(output_dir=temp_dir)
        
        # Add mock report
        report = ProductMatchReport(
            amazon_asin="TEST123",
            amazon_title="Test Product",
            amazon_brand="TestBrand",
            search_query="test product",
            alibaba_results_count=5,
            best_match_id="ali_123",
            best_match_title="Test Match",
            best_match_score=0.75,
            is_match=True,
            matcher_name="word_overlap",
        )
        reporter.add_report(report)
        
        # Add mock metrics
        collector = MetricsCollector("word_overlap", 0.5, 1)
        from src.matchers.base_matcher import MatchResult
        collector.record_result(
            MatchResult("Test", "Match", "id1", 0.75, "word_overlap"),
            5
        )
        reporter.set_metrics(collector.get_metrics())
        
        # Save JSON
        json_path = reporter.save_json()
        
        assert os.path.exists(json_path)
        
        with open(json_path) as f:
            data = json.load(f)
        
        assert "metrics" in data
        assert "matches" in data
        assert len(data["matches"]) == 1
        assert data["matches"][0]["amazon_asin"] == "TEST123"
        
        print(f"✓ test_reporter_json_output")
    finally:
        shutil.rmtree(temp_dir)


def test_reporter_csv_output():
    """Test CSV output generation."""
    temp_dir = tempfile.mkdtemp()
    
    try:
        reporter = Reporter(output_dir=temp_dir)
        
        # Add mock reports
        for i in range(3):
            report = ProductMatchReport(
                amazon_asin=f"TEST{i}",
                amazon_title=f"Test Product {i}",
                amazon_brand=None,
                search_query=f"test {i}",
                alibaba_results_count=i,
                best_match_id=f"ali_{i}" if i > 0 else None,
                best_match_title=f"Match {i}" if i > 0 else None,
                best_match_score=0.5 * i,
                is_match=i > 1,
                matcher_name="weighted",
            )
            reporter.add_report(report)
        
        # Save CSV
        csv_path = reporter.save_csv()
        
        assert os.path.exists(csv_path)
        
        with open(csv_path) as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 3
        assert rows[0]["amazon_asin"] == "TEST0"
        
        print(f"✓ test_reporter_csv_output")
    finally:
        shutil.rmtree(temp_dir)


# =============================================================================
# Full Integration Test (with real API, optional)
# =============================================================================

def test_full_pipeline_real_api(run_real=False):
    """
    Test with real Alibaba API.
    Set run_real=True to actually call the API.
    """
    if not run_real:
        print("⊘ test_full_pipeline_real_api (skipped - set run_real=True to run)")
        return
    
    file_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "amazon_items.json"
    )
    
    # Create temp output dir
    temp_dir = tempfile.mkdtemp()
    
    try:
        pipeline = MatchingPipeline(
            matcher_name="word_overlap",
            threshold=0.5,
            amazon_file=file_path,
        )
        pipeline.reporter = Reporter(output_dir=temp_dir)
        
        reporter = pipeline.run(limit=2, verbose=False)
        
        files = reporter.save_all()
        
        assert os.path.exists(files["json"])
        assert os.path.exists(files["csv"])
        
        print(f"✓ test_full_pipeline_real_api")
    finally:
        shutil.rmtree(temp_dir)


# =============================================================================
# Run All Tests
# =============================================================================

def run_all_e2e_tests(include_real_api=False):
    """Run all end-to-end tests."""
    print("\n" + "=" * 60)
    print("RUNNING END-TO-END TESTS")
    print("=" * 60 + "\n")
    
    tests = [
        # Data loading
        test_load_amazon_products,
        test_count_amazon_products,
        
        # Query extraction
        test_extract_keywords_max_length,
        test_extract_keywords_with_brand,
        
        # Pipeline with mock
        test_pipeline_with_mock,
        test_pipeline_metrics,
        
        # Reporter
        test_reporter_json_output,
        test_reporter_csv_output,
    ]
    
    if include_real_api:
        tests.append(lambda: test_full_pipeline_real_api(run_real=True))
    else:
        tests.append(test_full_pipeline_real_api)
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"END-TO-END TESTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    # Parse args for real API test
    include_real = "--real-api" in sys.argv
    success = run_all_e2e_tests(include_real_api=include_real)
    sys.exit(0 if success else 1)

