# 📦 Product Matching System

A research framework for matching Amazon products to Alibaba products using text-based similarity algorithms.

## 🎯 Goal

Find matching products between Amazon and Alibaba and provide confidence scores for each match. This system is designed as a **research framework** to test and compare different matching algorithms.

## 🏗️ Architecture

```
frame_proj/
├── src/
│   ├── data/                    # Data loading & API clients
│   │   ├── amazon_loader.py     # Load Amazon products from JSON
│   │   └── alibaba_client.py    # Wrapper for alibaba_search.py
│   │
│   ├── query/                   # Query generation
│   │   └── keyword_extractor.py # Extract keywords from titles (max 50 chars)
│   │
│   ├── matchers/                # Matching algorithms (pluggable)
│   │   ├── base_matcher.py      # Abstract base class
│   │   ├── word_overlap.py      # Jaccard similarity
│   │   └── weighted_matcher.py  # Weighted scoring (brand > keywords > specs)
│   │
│   ├── evaluation/              # Metrics & reporting
│   │   ├── metrics.py           # Match rates, score statistics
│   │   └── reporter.py          # JSON + CSV output
│   │
│   └── pipeline.py              # Orchestrates the full matching flow
│
├── tests/                       # Test suite
│   ├── test_matchers.py         # Unit tests for matchers
│   ├── test_end_to_end.py       # Integration tests
│   └── run_tests.py             # Test runner
│
├── experiments/                 # Experiment results (JSON + CSV)
├── main.py                      # CLI entry point
├── config.py                    # Configuration settings
│
├── alibaba_search.py            # [PROVIDED] Original Alibaba API function
└── amazon_items.json            # [PROVIDED] Source Amazon product data
```

### Provided Resources

These files were provided with the assignment:

| File | Description |
|------|-------------|
| `alibaba_search.py` | Original Alibaba API function `alibaba_get_search_result_titles()` |
| `amazon_items.json` | 374 Amazon products with titles, descriptions, prices, categories |

Our `src/data/alibaba_client.py` **wraps** the original `alibaba_search.py` to:
- Provide a clean class-based interface
- Return structured `AlibabaProduct` objects
- Enable easy mocking for tests

### Design Principles

| Principle | Implementation |
|-----------|----------------|
| **Modular** | Each component is independent; developers can work on different modules without interference |
| **Pluggable Matchers** | Add new algorithms by inheriting from `BaseMatcher` |
| **Research-Oriented** | Easy to compare algorithms with consistent metrics |
| **Scalable Design** | Clean interfaces allow future conversion to microservices |

## 🚀 Quick Start

### Requirements

- **Python 3.7+** (uses `dataclasses`, `typing` features)

### Installation

```bash
pip install -r requirements.txt
```

### Run Matching

```bash
# Run with default matcher (word_overlap)
python main.py --limit 10

# Run with weighted matcher
python main.py --matcher weighted --limit 10

# Compare all matchers
python main.py --compare-all --limit 20

# Full run (all 374 products)
python main.py --matcher weighted
```

### CLI Options

| Option | Description |
|--------|-------------|
| `--matcher NAME` | Choose algorithm: `word_overlap` or `weighted` |
| `--threshold FLOAT` | Minimum score to consider a match (default: 0.5) |
| `--limit N` | Process only N products (for testing) |
| `--compare-all` | Run all matchers and compare results |
| `--no-save` | Don't save output files |
| `--quiet` | Minimal output |

### Run Tests

```bash
# Run all tests
python tests/run_tests.py

# Run only matcher tests
python tests/run_tests.py --matchers

# Run only end-to-end tests
python tests/run_tests.py --e2e
```

## 🔧 Matching Algorithms

### 1. Word Overlap (Jaccard Similarity)

Simple word-based matching using Jaccard coefficient.

```
Score = |words in common| / |total unique words|
```

**Pros:** Simple, fast, interpretable  
**Cons:** All words weighted equally

### 2. Weighted Matcher

Assigns different weights to different word types:

| Word Type | Weight | Example |
|-----------|--------|---------|
| Brand name | 3.0 | "GOADROM", "KAMTRON" |
| Product keywords | 2.0 | "led", "camera", "printer" |
| Specs/model numbers | 1.5 | "5050", "1080P", "IP65" |
| Other words | 1.0 | general words |
| Stopwords | 0.0 | "the", "for", "with" |

**Pros:** Better precision, brand matching  
**Cons:** Requires tuning weights

## 📊 Sample Results

Running on 3 sample products:

| Matcher | Match Rate | Avg Score |
|---------|------------|-----------|
| word_overlap | 33.3% | 0.361 |
| weighted | 66.7% | 0.501 |

## ➕ Adding a New Matcher

1. Create a new file in `src/matchers/`:

```python
from .base_matcher import BaseMatcher

class MyNewMatcher(BaseMatcher):
    name = "my_new_matcher"
    
    def score(self, amazon_title: str, alibaba_title: str) -> float:
        # Your matching logic here
        # Return score between 0.0 and 1.0
        return 0.5
```

2. Register it in `src/matchers/__init__.py`:

```python
from .my_new_matcher import MyNewMatcher

MATCHERS = {
    "word_overlap": WordOverlapMatcher,
    "weighted": WeightedMatcher,
    "my_new_matcher": MyNewMatcher,  # Add here
}
```

3. Run with your matcher:

```bash
python main.py --matcher my_new_matcher
```

## 📁 Output Format

### JSON (`experiments/results_{matcher}_{timestamp}.json`)

```json
{
  "generated_at": "2024-01-01T12:00:00",
  "metrics": {
    "config": { "matcher_name": "weighted", "threshold": 0.5 },
    "rates": { "match_rate": 0.667 },
    "scores": { "avg_score": 0.501, "median_score": 0.517 }
  },
  "matches": [
    {
      "amazon_asin": "B07T9K4XKN",
      "amazon_title": "Led Strip Lights...",
      "best_match": { "id": "123", "title": "LED Strip...", "score": 0.75 }
    }
  ]
}
```

### CSV (`experiments/results_{matcher}_{timestamp}.csv`)

| amazon_asin | amazon_title | best_match_id | best_match_score | is_match |
|-------------|--------------|---------------|------------------|----------|
| B07T9K4XKN | Led Strip... | 123 | 0.75 | True |

## 💭 Thought Process

### Approach

1. **Query Generation**: Amazon titles are long; extract most meaningful keywords (brand, product type, specs) within configurable limit (`MAX_QUERY_LENGTH`, default: 50 chars)
2. **Text Similarity**: Compare extracted query against Alibaba results using word-based similarity
3. **Weighted Scoring**: Prioritize important words (brand, product keywords) over generic terms
4. **Threshold Selection**: 0.5 as default; can be tuned per use case

### Why This Architecture?

- **Research Framework**: Easy to add/compare algorithms without changing other code
- **Modular Design**: Different developers can work on matchers, evaluation, or data layers independently
- **Scalability Ready**: Each module has clean interfaces that can become microservices

## 🔮 Future Improvements

### 1. Alibaba Client Refactor

The current implementation wraps the provided `alibaba_search.py`. For production, we should create a direct API client with better error handling and rate limiting:

```
class AlibabaClient:
    MAX_QUERY_LENGTH = 50
    BASE_URL = "https://open-s.alibaba.com/openservice/galleryProductOfferResultViewService"
    
    def __init__(self):
        # Configure API params: appName, appKey, searchweb, fsb, IndexArea, CatId
        # Store in self.params for reuse
    
    def search(query):
        # 1. Truncate query to MAX_QUERY_LENGTH
        # 2. Make HTTP GET request to BASE_URL with params
        # 3. Parse JSON response
        # 4. Extract product IDs and titles from offerList
        # 5. Return Dict[product_id -> AlibabaProduct]
        # 6. Handle errors gracefully (return empty dict)
    
    def search_raw(query):
        # Return Dict[product_id -> title_string]
```

This would enable:
- Better error handling and retries
- Rate limiting to avoid API throttling
- Caching of results
- Async/concurrent requests for batch processing

### 2. Additional Improvements (Given More Time)

| Improvement | Description |
|-------------|-------------|
| **TF-IDF Matcher** | Use TF-IDF vectors for smarter word weighting |
| **Fuzzy Matching** | Use Levenshtein distance for typo tolerance |
| **Semantic Matching** | Use word embeddings (Word2Vec, BERT) |
| **Caching Layer** | Cache Alibaba results to reduce API calls |
| **Async Processing** | Concurrent API calls for faster throughput |
| **Ground Truth Dataset** | Create labeled data for precision/recall metrics |
| **Query Strategy Comparison** | Test different keyword extraction methods |
| **Category Filtering** | Use Amazon categories to filter Alibaba results |
| **Runtime Metrics** | Track execution time, API latency, throughput per matcher |

### 3. Scaling to Production

For large-scale deployment:

1. **Microservices**: Split into Query Service, Matcher Service, Search Service
2. **Message Queue**: Use a message queue for async processing
3. **Caching**: Cache Alibaba API responses to reduce load
4. **Database**: Store results in a database for historical analysis
5. **Monitoring**: Add metrics and logging for observability

## 📚 Reading Materials

- [Jaccard Similarity](https://en.wikipedia.org/wiki/Jaccard_index) - Word overlap algorithm
- [TF-IDF](https://en.wikipedia.org/wiki/Tf%E2%80%93idf) - Term frequency weighting
- [Product Matching in E-commerce](https://arxiv.org/abs/2009.07032) - Academic approaches
- [FuzzyWuzzy/RapidFuzz](https://github.com/maxbachmann/RapidFuzz) - Fuzzy string matching

## 📄 License

This project was created as a home exercise for Frame.

