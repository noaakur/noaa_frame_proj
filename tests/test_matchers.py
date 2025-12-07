"""
Unit tests for matching algorithms.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.matchers import WordOverlapMatcher, WeightedMatcher, get_matcher, MATCHERS


# =============================================================================
# Word Overlap Matcher Tests
# =============================================================================

def test_word_overlap_identical_strings():
    """Identical strings should have score of 1.0"""
    matcher = WordOverlapMatcher()
    score = matcher.score("LED Strip Lights RGB", "LED Strip Lights RGB")
    assert score == 1.0, f"Expected 1.0, got {score}"
    print("✓ test_word_overlap_identical_strings")


def test_word_overlap_no_common_words():
    """No common words should have score of 0.0"""
    matcher = WordOverlapMatcher()
    score = matcher.score("LED Strip Lights", "Camera Security Wireless")
    assert score == 0.0, f"Expected 0.0, got {score}"
    print("✓ test_word_overlap_no_common_words")


def test_word_overlap_partial_match():
    """Partial match should be between 0 and 1"""
    matcher = WordOverlapMatcher()
    # "LED Strip Lights RGB" vs "LED Strip Light 5050 RGB"
    # Common: LED, Strip, RGB (3) + Light/Lights counts as different
    # Amazon: {led, strip, lights, rgb} = 4 words
    # Alibaba: {led, strip, light, 5050, rgb} = 5 words
    # Intersection: {led, strip, rgb} = 3
    # Union: {led, strip, lights, light, 5050, rgb} = 6
    # Jaccard = 3/6 = 0.5
    score = matcher.score("LED Strip Lights RGB", "LED Strip Light 5050 RGB")
    assert 0 < score < 1, f"Expected between 0 and 1, got {score}"
    print(f"✓ test_word_overlap_partial_match (score: {score:.3f})")


def test_word_overlap_case_insensitive():
    """Matching should be case insensitive by default"""
    matcher = WordOverlapMatcher(case_sensitive=False)
    score = matcher.score("LED STRIP LIGHTS", "led strip lights")
    assert score == 1.0, f"Expected 1.0, got {score}"
    print("✓ test_word_overlap_case_insensitive")


def test_word_overlap_empty_string():
    """Empty strings should return 0.0"""
    matcher = WordOverlapMatcher()
    assert matcher.score("", "LED Strip") == 0.0
    assert matcher.score("LED Strip", "") == 0.0
    assert matcher.score("", "") == 0.0
    print("✓ test_word_overlap_empty_string")


def test_word_overlap_score_range():
    """Score should always be between 0 and 1"""
    matcher = WordOverlapMatcher()
    test_cases = [
        ("A B C D E F G", "X Y Z"),
        ("LED", "LED Light Strip RGB 5050 SMD Waterproof"),
        ("Short", "This is a very long product title with many words"),
    ]
    for amazon, alibaba in test_cases:
        score = matcher.score(amazon, alibaba)
        assert 0.0 <= score <= 1.0, f"Score {score} out of range for '{amazon}' vs '{alibaba}'"
    print("✓ test_word_overlap_score_range")


# =============================================================================
# Weighted Matcher Tests
# =============================================================================

def test_weighted_brand_boost():
    """Brand match should boost score significantly"""
    matcher_with_brand = WeightedMatcher(brand="GOADROM")
    matcher_without_brand = WeightedMatcher(brand=None)
    
    amazon = "GOADROM LED Strip Lights"
    alibaba = "GOADROM LED Strip Light RGB"
    
    score_with = matcher_with_brand.score(amazon, alibaba)
    score_without = matcher_without_brand.score(amazon, alibaba)
    
    assert score_with > score_without, f"Brand boost failed: {score_with} should be > {score_without}"
    print(f"✓ test_weighted_brand_boost (with: {score_with:.3f}, without: {score_without:.3f})")


def test_weighted_product_keywords():
    """Product keywords should contribute to score"""
    matcher = WeightedMatcher()
    
    # "camera" and "wireless" are product keywords
    score = matcher.score("Wireless Camera 1080P", "WiFi Camera Wireless HD")
    assert score > 0.5, f"Product keywords should give decent score, got {score}"
    print(f"✓ test_weighted_product_keywords (score: {score:.3f})")


def test_weighted_no_match():
    """Completely different products should score near 0"""
    matcher = WeightedMatcher()
    score = matcher.score("LED Strip Lights RGB", "Pillow Memory Foam Cervical")
    assert score < 0.1, f"Different products should score low, got {score}"
    print(f"✓ test_weighted_no_match (score: {score:.3f})")


def test_weighted_score_range():
    """Score should always be between 0 and 1"""
    matcher = WeightedMatcher(brand="TestBrand")
    test_cases = [
        ("TestBrand LED Strip Lights RGB 5050", "TestBrand LED Strip 5050 RGB SMD"),
        ("Short title", "Another short one"),
        ("A", "B"),
    ]
    for amazon, alibaba in test_cases:
        score = matcher.score(amazon, alibaba)
        assert 0.0 <= score <= 1.0, f"Score {score} out of range"
    print("✓ test_weighted_score_range")


def test_weighted_stopwords_ignored():
    """Low value words should not contribute to score"""
    matcher = WeightedMatcher()
    
    # These are mostly stopwords
    score1 = matcher.score("the a an for with and", "the a an for with and")
    # All stopwords filtered, should be 0 or very low
    assert score1 == 0.0, f"Stopwords only should score 0, got {score1}"
    print("✓ test_weighted_stopwords_ignored")


# =============================================================================
# Matcher Registry Tests
# =============================================================================

def test_get_matcher_word_overlap():
    """get_matcher should return correct matcher type"""
    matcher = get_matcher("word_overlap")
    assert isinstance(matcher, WordOverlapMatcher)
    print("✓ test_get_matcher_word_overlap")


def test_get_matcher_weighted():
    """get_matcher should return correct matcher type"""
    matcher = get_matcher("weighted")
    assert isinstance(matcher, WeightedMatcher)
    print("✓ test_get_matcher_weighted")


def test_get_matcher_invalid():
    """get_matcher should raise error for invalid name"""
    try:
        get_matcher("invalid_matcher")
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
    print("✓ test_get_matcher_invalid")


def test_matchers_registry():
    """MATCHERS registry should contain expected matchers"""
    assert "word_overlap" in MATCHERS
    assert "weighted" in MATCHERS
    assert len(MATCHERS) == 2
    print("✓ test_matchers_registry")


# =============================================================================
# Find Best Match Tests
# =============================================================================

def test_find_best_match():
    """find_best_match should return highest scoring result"""
    matcher = WordOverlapMatcher()
    
    amazon = "LED Strip Lights RGB 5050"
    alibaba_results = {
        "id1": "Pillow Memory Foam",  # No match
        "id2": "LED Strip Light RGB",  # Good match
        "id3": "LED Light Bulb",  # Partial match
    }
    
    best = matcher.find_best_match(amazon, alibaba_results)
    assert best is not None
    assert best.alibaba_id == "id2", f"Expected id2, got {best.alibaba_id}"
    print(f"✓ test_find_best_match (best: {best.alibaba_id}, score: {best.score:.3f})")


def test_find_best_match_with_threshold():
    """find_best_match should respect threshold"""
    matcher = WordOverlapMatcher()
    
    amazon = "LED Strip Lights RGB"
    alibaba_results = {
        "id1": "Something completely different here",
    }
    
    # With high threshold, should return None
    best = matcher.find_best_match(amazon, alibaba_results, threshold=0.9)
    assert best is None, f"Expected None with high threshold, got {best}"
    print("✓ test_find_best_match_with_threshold")


# =============================================================================
# Run All Tests
# =============================================================================

def run_all_matcher_tests():
    """Run all matcher tests."""
    print("\n" + "=" * 60)
    print("RUNNING MATCHER TESTS")
    print("=" * 60 + "\n")
    
    tests = [
        # Word Overlap tests
        test_word_overlap_identical_strings,
        test_word_overlap_no_common_words,
        test_word_overlap_partial_match,
        test_word_overlap_case_insensitive,
        test_word_overlap_empty_string,
        test_word_overlap_score_range,
        
        # Weighted matcher tests
        test_weighted_brand_boost,
        test_weighted_product_keywords,
        test_weighted_no_match,
        test_weighted_score_range,
        test_weighted_stopwords_ignored,
        
        # Registry tests
        test_get_matcher_word_overlap,
        test_get_matcher_weighted,
        test_get_matcher_invalid,
        test_matchers_registry,
        
        # Find best match tests
        test_find_best_match,
        test_find_best_match_with_threshold,
    ]
    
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
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"MATCHER TESTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_matcher_tests()
    sys.exit(0 if success else 1)

