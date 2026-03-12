# Adding New Entity Types

## Table of contents

- [Overview](#overview)
- [1. Register the entity in SupportedEntities](#1-register-the-entity-in-supportedentities)
- [2. Implement the generator method](#2-implement-the-generator-method)
  - [Option A: Using Faker](#option-a-using-faker)
  - [Option B: Custom Python logic](#option-b-custom-python-logic)
  - [Option C: Using a fixed vocabulary (JSON asset)](#option-c-using-a-fixed-vocabulary-json-asset)
- [3. Add OCR error rules (optional)](#3-add-ocr-error-rules-optional)
- [4. Add post-processing heuristics (optional)](#4-add-post-processing-heuristics-optional)
- [5. Rebuild the package](#5-rebuild-the-package)
- [Fully working example: Adding Blood Groups (fixed vocabulary)](#full-worked-example-adding-blood-groups-fixed-vocabulary)
- [Fully working example: Adding Service Description (Faker)](#full-worked-example-adding-service-description-faker)
- [Fully working example: Adding Random Count (custom Python logic)](#full-worked-example-adding-random-count-custom-python-logic)

## Overview

Follow these steps to add a new entity type to the generator. The process involves defining the entity, implementing its generation logic, and optionally adding OCR error simulation and post-processing heuristics.

There are three generation patterns:
- **Faker-based** — use the [Faker](https://faker.readthedocs.io/en/master/) library to generate values procedurally (names, emails, PESELs, etc.)
- **Custom Python logic** — use `random`, `string`, or other stdlib modules to compute values directly (numbers, digits, dates, counts, etc.)
- **Fixed vocabulary** — draw from a static list of values stored in a JSON file (legal bases, blood groups, etc.)

## 1. Register the entity in `SupportedEntities`

**File:** `golemator/generator/supported_entities.py`

Add an entry to the `SupportedEntities` enum. Each entry is a dict with:

| Key | Type | Description |
|-----|------|-------------|
| `name` | `str` | Human-readable label used in the output dataset |
| `function` | `callable` | A `@staticmethod` on `CustomEntityGenerator` (or a lambda) that returns the generated value |
| `regex` | `str` | Regex matched against template placeholder names to detect this entity |

Example:
```python
NEW_ENTITY = {
    "name": "new_entity",
    "function": CustomEntityGenerator.generate_new_entity,
    "regex": r"new_entity(_[a-zA-Z0-9_]+)?",
}
```

### Regex conventions for placeholder matching

The `regex` field allows **named variants** — e.g. `imie_nazwisko_pacjenta` and `imie_nazwisko_lekarza`
both match the `imie_nazwisko` entity via `r"imie_nazwisko(_[a-zA-Z0-9_]+)?"` and each generates an
independent value.

## 2. Implement the generator method

**File:** `golemator/generator/entity_generator.py`

Add a `@staticmethod` on `CustomEntityGenerator`. The approach differs depending on how values are sourced.

### Option A: Using Faker

Use the [Faker](https://faker.readthedocs.io/en/master/) library (preconfigured with Polish locale as `CustomEntityGenerator.fake`) to generate realistic values procedurally.

```python
@staticmethod
def generate_name_surname():
    return CustomEntityGenerator.fake.name()
```

Faker methods already used in the project: `fake.first_name()`, `fake.last_name()`, `fake.email()`,
`fake.pesel()`, `fake.nip()`, `fake.address()`, `fake.text()`, `fake.uuid4()`, etc.

See [Faker providers](https://faker.readthedocs.io/en/master/providers.html) and the
[Polish locale (`pl_PL`)](https://faker.readthedocs.io/en/master/locales/pl_PL.html) for the full list.

**No changes to `PossibleValuesKeys` or `default_possible_entities.json` are needed for Faker-based entities.**

### Option B: Custom Python logic

For simple computed values (numbers, digits, formatted strings) that don't need Faker or a static vocabulary, use Python's `random`, `string`, or other stdlib modules directly.

```python
@staticmethod
def generate_random_count():
    return str(round(random.uniform(1, 20), 1))
```

Other examples already in the project: `random_number()` (`random.randint`), `random_digit()`, `random_street_number()`, date component generators, etc.

**No changes to `PossibleValuesKeys` or `default_possible_entities.json` are needed for this pattern.**

### Option C: Using a fixed vocabulary (JSON asset)

If the entity draws from a fixed list of values rather than procedural generation, three additional files must be updated:

**1. Add an enum key to `PossibleValuesKeys`** in `golemator/utils/enums.py`:

```python
class PossibleValuesKeys(str, Enum):
    # ... existing keys ...
    MY_ENTITY = "my_entity"
```

**2. Add the vocabulary to `golemator/data/default_possible_entities.json`:**

```json
{
    "my_entity": [
        "value_1",
        "value_2",
        "value_3"
    ]
}
```

**3. Use `possible_entities` in your generator method** (`golemator/generator/entity_generator.py`):

```python
@staticmethod
def generate_my_entity():
    return random.choice(
        CustomEntityGenerator.possible_entities.get(
            PossibleValuesKeys.MY_ENTITY
        )
    )
```

## 3. Add OCR error rules (optional)

**File:** `golemator/generator/ocr_errors.py`

If the entity can suffer from OCR errors, extend `random_input_map` in `RandomOcrErrorsGenerator.__init__` with a key prefix matching your placeholder name. The key is matched as a **substring** of the placeholder name via `if key in name`.

```python
class RandomOcrErrorsGenerator:
    def __init__(self):
        self.random_input_map = {
            # ... existing entries ...
            "my_entity_": [
                {
                    "function": self.input_random_chars,
                    "params": {"chars": string.ascii_letters, "max_num_chars": 3},
                },
                {
                    "function": self.input_random_spaces,
                    "params": {"max_num_spaces": 2},
                },
            ],
        }
```

Available OCR error functions:
- `input_random_chars(text, chars, max_num_chars)` — inserts 1–`max_num_chars` random characters from `chars`
- `input_random_spaces(text, max_num_spaces)` — inserts 1–`max_num_spaces` random spaces

## 4. Add post-processing heuristics (optional)

**File:** `golemator/postprocessing/heuristics.py`

Post-processing normalises generated values (e.g. formatting dates, cleaning up company name spacing).

1. Add a method to `HeuristicPostprocessor`:
   ```python
   def _process_my_entity(self, text: str) -> str:
       # normalisation logic here
       return text
   ```

2. Register it in `heuristics_map` inside `__init__`:
   ```python
   self.heuristics_map = {
       # ... existing entries ...
       "my_entity": [self._process_my_entity],
   }
   ```

If your heuristic needs configuration constants (regexes, valid formats, etc.), add them to
`golemator/postprocessing/heuristics_config.py`.

## 5. Rebuild the package

After modifying source files, reinstall so changes take effect:

```bash
pip install -e ".[all]"       # Linux / macOS
pip install -e ".[all-win]"   # Windows
```

> **Tip:** If you originally installed with `pip install -e .` (editable mode), Python picks up
> source changes automatically and you only need to reinstall when you change `pyproject.toml`
> or add new data files.

---

## Fully working example: Adding Blood Groups (fixed vocabulary)

### I. Register in `SupportedEntities`

**File:** `golemator/generator/supported_entities.py`

```python
GRUPA_KRWI = {
    "name": "grupa_krwi",
    "function": CustomEntityGenerator.generate_random_blood_group,
    "regex": r"grupa_krwi(_[a-zA-Z0-9_]+)?"
}
```

### II. Add generator method

**File:** `golemator/generator/entity_generator.py`

```python
@staticmethod
def generate_random_blood_group():
    return random.choice(
        CustomEntityGenerator.possible_entities.get(
            PossibleValuesKeys.GRUPA_KRWI
        )
    )
```

### III. Add value key to `PossibleValuesKeys`

**File:** `golemator/utils/enums.py`

```python
GRUPA_KRWI = "grupa_krwi"
```

Blood groups are not in Faker, so a value key and JSON vocabulary are required.

### IV. Add values to `default_possible_entities.json`

**File:** `golemator/data/default_possible_entities.json`

```json
"grupa_krwi": [
    "A Rh+",
    "A Rh-",
    "B Rh+",
    "B Rh-",
    "AB Rh+",
    "AB Rh-",
    "0 Rh+",
    "0 Rh-"
]
```

---

## Fully working example: Adding Service Description (Faker)

This example shows the simpler Faker-based flow — no `PossibleValuesKeys` or JSON changes needed.

### I. Register in `SupportedEntities`

**File:** `golemator/generator/supported_entities.py`

```python
OPIS_USLUGI = {
    "name": "opis_uslugi",
    "function": CustomEntityGenerator.generate_service_description,
    "regex": r"opis_uslugi(_[a-zA-Z0-9_]+)?",
}
```

### II. Add generator method

**File:** `golemator/generator/entity_generator.py`

```python
@staticmethod
def generate_service_description():
    return CustomEntityGenerator.fake.text()
```

That's it — Faker handles the generation, so steps III and IV (PossibleValuesKeys, JSON) are not needed.

---

## Fully working example: Adding Random Count (custom Python logic)

This example shows the custom Python logic flow — no Faker, no JSON vocabulary needed.

### I. Register in `SupportedEntities`

**File:** `golemator/generator/supported_entities.py`

```python
ZABIEGI_LICZBA = {
    "name": "zabiegi",
    "function": CustomEntityGenerator.generate_random_count,
    "regex": r"zabiegi(_[a-zA-Z0-9_]+)?",
}
```

### II. Add generator method

**File:** `golemator/generator/entity_generator.py`

```python
@staticmethod
def generate_random_count():
    return str(round(random.uniform(1, 20), 1))
```

That's it — the value is computed from `random` directly, so no `PossibleValuesKeys` or JSON changes are needed.
