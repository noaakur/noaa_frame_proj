"""
Configuration settings for the product matching system.
"""

# Paths
AMAZON_ITEMS_PATH = "amazon_items.json"
EXPERIMENTS_DIR = "experiments"

# Matching threshold (0.0 - 1.0)
# Products with confidence score >= threshold are considered matches
MATCH_THRESHOLD = 0.5

# Query generation
MAX_QUERY_LENGTH = 50  # Alibaba API limit

# Available matchers
AVAILABLE_MATCHERS = ["word_overlap", "weighted"]
DEFAULT_MATCHER = "word_overlap"

