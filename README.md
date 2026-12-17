# EthniData

**Name analysis engine** — estimate likely country, region, language, gender and religion labels from first/last names using a bundled offline SQLite database (415K+ records, 238 countries, 72 languages), with explainability, morphology detection, and a synthetic data generator.

[![PyPI version](https://badge.fury.io/py/ethnidata.svg)](https://pypi.org/project/ethnidata/)
[![Build](https://github.com/teyfikoz/ethnidata/actions/workflows/publish.yml/badge.svg)](https://github.com/teyfikoz/ethnidata/actions/workflows/publish.yml)
[![CI](https://github.com/teyfikoz/ethnidata/actions/workflows/ci.yml/badge.svg)](https://github.com/teyfikoz/ethnidata/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Sponsors](https://img.shields.io/github/sponsors/teyfikoz?label=Sponsor&logo=GitHub)](https://github.com/sponsors/teyfikoz)

## Support the Project

If EthniData saves you time or powers your product, consider [sponsoring on GitHub](https://github.com/sponsors/teyfikoz). Every contribution helps keep the dataset updated and the library maintained.

## Installation

```bash
pip install ethnidata
```

## Quick Start

```python
from ethnidata import EthniData

ed = EthniData()

# Predict nationality from first name
result = ed.predict_nationality("Ahmet")
print(result["country"])         # TUR
print(result["country_name"])    # Türkiye
print(result["confidence"])      # 0.1829
print(result["region"])          # Asia
print(result["language"])        # Turkish

# With explainability
result = ed.predict_nationality("Yılmaz", name_type="last", explain=True)
print(result["ambiguity_score"])                     # 0.8824 (1.0 = maximally ambiguous)
print(result["confidence_level"])                    # Low
print(result["morphology_signal"]["primary_type"])   # turkic
print(result["explanation"]["why"][0])               # Moderate presence in Türkiye records
```

Predictions are frequency-based lookups in the bundled database and are often
ambiguous: always look at `confidence`, `top_countries` and `ambiguity_score`
rather than only the top answer.

---

## Features at a Glance

| Feature | Description |
|---------|-------------|
| **Nationality** | 238 countries — predict country of origin from name |
| **Gender** | `'M'` / `'F'` (or `None` if unknown) with share of matching records |
| **Religion** | Label from the database (see coverage below) |
| **Ethnicity** | Country-level label derived from the nationality prediction |
| **Region** | 5 continental regions + `Other` |
| **Language** | 72 languages associated with name origin |
| **Explainability** | Human-readable reasons for every prediction |
| **Morphology** | 9 cultural pattern detectors (Gaelic, Slavic, Arabic, etc.) |
| **Ambiguity Score** | Shannon entropy — 0 = certain, 1 = maximally ambiguous |
| **Synthetic Data** | Privacy-safe name generation for testing/research |
| **🤖 Deep ML Model** | Char-CNN trained on **20,461 real names** from Kaggle — 20 country classes, lazy-loaded from HuggingFace Hub |

## 🤖 ML Name Origin Model (v5.1 — Real Kaggle Data)

Char-CNN model trained on **real name-ethnicity data** from Kaggle
(`louisteitelbaum/american-names-by-multi-ethnic-national-origin`, CC-BY-SA-4.0).
Not synthetic. Not guessed. Actual labeled data.

<!-- readme-test: skip -->
```python
# requires: pip install "ethnidata[hf]" (downloads the model from the HF Hub)
from ethnidata.ml_model import NameOriginModelLoader

loader = NameOriginModelLoader()
result = loader.predict("Mohammed", top_k=5)
# ML path:       {'country': ..., 'confidence': ..., 'top_5': [{'country': ..., 'confidence': ...}, ...], 'source': 'ml_model'}
# fallback path: {'country': ..., 'country_name': ..., 'confidence': ..., 'source': 'rule_based'}
```

> **Known issue:** the currently published model metadata on the Hub has no
> `char2idx` mapping, so `predict()` falls back to the rule-based database
> lookup (`'source': 'rule_based'`) instead of running the ONNX model.

**Model details:**
- Dataset: 20,461 real records, 20 country classes (African, Arabic, British, Chinese, German, Turkish…)
- Architecture: Char-CNN (Embedding → Conv1D×3 → GlobalMaxPool → FC×Softmax)
- Test accuracy: **26.6%** on 20-class problem (5.3× better than random baseline of 5%)
- Model: [`teyfikoz/ethnidata-name-model`](https://huggingface.co/teyfikoz/ethnidata-name-model) on HuggingFace Hub
- Fully offline after first download → cached at `~/.cache/ethnidata/`

---

## Database Coverage

Bundled `ethnidata.db` (shipped inside the wheel, fully offline):

| | Count |
|---|---|
| Records | 415,734 (169,197 first names · 246,537 last names) |
| Countries | 238 |
| Languages | 72 |
| Regions | 6 (Africa, Americas, Asia, Europe, Oceania, Other) |

Records with a religion label:

| Religion | Records |
|----------|---------|
| Christianity | 122,247 |
| Islam | 69,729 |
| Buddhism | 6,888 |
| Judaism | 4,850 |
| Hinduism | 3,942 |

About half of the records have no religion label, and roughly 40% of rows come
from sources labelled `synthetic` / `synthetic_expanded`. You can check the
numbers yourself:

```python
from ethnidata import EthniData

stats = EthniData().get_stats()
print(stats["countries"])   # 238
print(stats["languages"])   # 72
print(stats["total_first_names"] + stats["total_last_names"])   # 415734
```

---

## Nationality Prediction

```python
from ethnidata import EthniData

ed = EthniData()

# Last name
r = ed.predict_nationality("Tanaka", name_type="last")
print(r["country_name"])   # Japan
print(r["confidence"])     # 0.75
print([c["country"] for c in r["top_countries"]])   # ['JPN', 'BTN', 'LAO', 'CHN', 'KHM']

# First name: results can be spread over many countries
r = ed.predict_nationality("Giuseppe")
print(r["country_name"])   # Italy
print(r["confidence"])     # 0.1829

# With explanation
r = ed.predict_nationality("O'Brien", name_type="last", explain=True)
print(r["morphology_signal"]["primary_pattern"])   # o'
print(r["morphology_signal"]["primary_type"])      # gaelic
print(r["explanation"]["why"][1])                  # Strong morphological patterns detected: o'
```

---

## Full Name Analysis

```python
from ethnidata import EthniData

ed = EthniData()

# Analyze first + last name together (first name weighted 0.4, last name 0.6)
result = ed.predict_full_name("Mehmet", "Yılmaz")
print(result["country_name"])  # Türkiye
print(result["confidence"])    # 0.48
print(result["language"])      # Turkish
print(result["region"])        # Asia

# With explainability
result = ed.predict_full_name("Giuseppe", "Rossi", explain=True)
print(result["country_name"])                          # Italy
print(result["ambiguity_score"])                       # 0.9674
print(result["explanation"]["confidence_breakdown"])   # {'frequency_strength': 0.5467, 'cross_source_agreement': 0.4533, 'name_uniqueness': 0.0, 'morphology_signal': 0.0, 'entropy_penalty': -0.2902}
```

`predict_full_name` returns country, region and language only; use
`predict_gender` / `predict_religion` for those attributes.

---

## Gender Prediction

```python
from ethnidata import EthniData

ed = EthniData()

print(ed.predict_gender("Maria")["gender"])    # F
print(ed.predict_gender("Carlos")["gender"])   # M
print(ed.predict_gender("Carlos"))             # {'name': 'carlos', 'gender': 'M', 'confidence': 1.0, 'distribution': {'M': 1.0}}
print(ed.predict_gender("Alex")["gender"])     # None (no gendered records for this name)
```

---

## Religion Prediction

```python
from ethnidata import EthniData

ed = EthniData()

print(ed.predict_religion("Fatima")["religion"])                    # Islam
print(ed.predict_religion("Arjun")["religion"])                     # Hinduism
print(ed.predict_religion("Cohen", name_type="last")["religion"])   # Judaism
print(ed.predict_religion("Harpreet")["religion"])                  # None (no labelled records)
```

---

## Morphology Detection

```python
from ethnidata.morphology import MorphologyEngine, NameFeatureExtractor

# Detect cultural pattern from name morphology alone
signal = MorphologyEngine.get_morphological_signal("O'Connor", "last")
print(signal["primary_pattern"])      # o'
print(signal["primary_type"])         # gaelic
print(signal["pattern_confidence"])   # 0.75

signal = MorphologyEngine.get_morphological_signal("Kowalski", "last")
print(signal["primary_pattern"])      # -ski
print(signal["primary_type"])         # slavic

# Extract simple linguistic features
features = NameFeatureExtractor.get_name_features("Nakamura")
print(features["length"])             # 8
print(features["ends_with_vowel"])    # True
print(features["vowel_ratio"])        # 0.5
```

---

## Ambiguity Scoring

```python
from ethnidata import EthniData

ed = EthniData()

# Normalized Shannon entropy over the top countries: 0.0 = certain, 1.0 = maximally ambiguous
r = ed.predict_nationality("O'Brien", name_type="last", explain=True)
print(r["ambiguity_score"], r["confidence_level"])   # 0.0 High
r = ed.predict_nationality("Ahmet", explain=True)
print(r["ambiguity_score"], r["confidence_level"])   # 0.9954 Low
```

---

## Synthetic Data Generation

`SyntheticDataEngine` samples names from a `FrequencyProvider` that you
implement. A minimal provider backed by the bundled database:

```python
from ethnidata import EthniData, FrequencyProvider, SyntheticConfig, SyntheticDataEngine

ed = EthniData()


class DBFrequencyProvider(FrequencyProvider):
    def _freq(self, country, name_type):
        rows = ed.conn.execute(
            "SELECT name, COUNT(*) AS n FROM names"
            " WHERE country_code = ? AND name_type = ? GROUP BY name",
            (country, name_type),
        ).fetchall()
        return {row["name"]: row["n"] for row in rows}

    def get_first_name_freq(self, country):
        return self._freq(country, "first")

    def get_last_name_freq(self, country):
        return self._freq(country, "last")


engine = SyntheticDataEngine(DBFrequencyProvider())
config = SyntheticConfig(size=20, country="TUR", include_probabilities=False)
records = engine.generate(config)

print(len(records))                # 20
print(records[0].origin_country)   # TUR
```

`SyntheticRecord` fields: `first_name`, `last_name`, `origin_country`,
`context_country`, `nationality_top1`, `nationality_topk`, `ethnicity_topk`.
Use `engine.export(records, cfg)` to write CSV or JSONL.

---

## Explainability Engine

```python
from ethnidata import ExplainabilityEngine

# Normalized Shannon entropy of a probability distribution
print(ExplainabilityEngine.calculate_ambiguity_score([1.0]))        # 0.0
print(ExplainabilityEngine.calculate_ambiguity_score([0.5, 0.5]))   # 1.0
print(ExplainabilityEngine.get_confidence_level(0.9, 0.1))          # High
```

With `explain=True`, `predict_nationality` / `predict_full_name` add
`ambiguity_score`, `confidence_level`, `morphology_signal` and an
`explanation` dict with `why` (list of reasons), `confidence_breakdown`,
`ambiguity_score` and `confidence_level`.

---

## Batch Processing

Requires pandas, which is not an ethnidata dependency (`pip install pandas`).

<!-- readme-test: skip -->
```python
import pandas as pd
from ethnidata import EthniData

ed = EthniData()

df = pd.DataFrame({
    "first_name": ["Ahmet", "Maria", "Hiroshi", "John"],
    "last_name":  ["Yılmaz", "Garcia", "Tanaka", "Smith"],
})

results = []
for _, row in df.iterrows():
    r = ed.predict_full_name(row["first_name"], row["last_name"])
    results.append({
        "country":    r["country_name"],
        "confidence": r["confidence"],
    })

df = df.join(pd.DataFrame(results))
print(df[["first_name", "last_name", "country", "confidence"]])
```

---

## Ethical Use

EthniData is designed for:
- **Research and analytics**: population studies, historical data analysis
- **Data quality**: enriching and validating name-country datasets
- **Privacy testing**: generating synthetic test data instead of using real PII
- **Academic use**: reproducible, transparent, citable

Not intended for individual profiling, discrimination, or surveillance. All predictions are probabilistic — treat with appropriate uncertainty.

---

## License

MIT — [Teyfik Öz](https://github.com/teyfikoz)
