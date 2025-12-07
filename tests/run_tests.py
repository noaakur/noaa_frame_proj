#!/usr/bin/env python3
"""
Simple test runner for all tests.

Usage:
    python tests/run_tests.py              # Run all tests (mock API)
    python tests/run_tests.py --real-api   # Include real API tests
    python tests/run_tests.py --matchers   # Run only matcher tests
    python tests/run_tests.py --e2e        # Run only end-to-end tests
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_matchers import run_all_matcher_tests
from tests.test_end_to_end import run_all_e2e_tests


def main():
    args = sys.argv[1:]
    
    run_matchers = True
    run_e2e = True
    include_real_api = False
    
    if "--matchers" in args:
        run_e2e = False
    if "--e2e" in args:
        run_matchers = False
    if "--real-api" in args:
        include_real_api = True
    
    print("\n" + "#" * 60)
    print("# PRODUCT MATCHING SYSTEM - TEST SUITE")
    print("#" * 60)
    
    all_passed = True
    
    if run_matchers:
        if not run_all_matcher_tests():
            all_passed = False
    
    if run_e2e:
        if not run_all_e2e_tests(include_real_api=include_real_api):
            all_passed = False
    
    print("\n" + "#" * 60)
    if all_passed:
        print("# ALL TESTS PASSED ✓")
    else:
        print("# SOME TESTS FAILED ✗")
    print("#" * 60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())

