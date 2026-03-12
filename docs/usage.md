# Usage

## Table of contents

- [Installation](#installation)
- [CLI](#cli)
- [Python API](#python-api)
  - [Generating a text dataset (text-mode)](#generating-a-text-dataset-text-mode)
  - [Generating documents (DOCX / PDF / images)](#generating-documents-docx--pdf--images)
- [Configuration file reference](#configuration-file-reference)
- [Template formats](#template-formats)
  - [Image-based templates](#image-based-templates-txt)
  - [DOCX-based templates](#docx-based-templates-docx--_entitiesjson)
- [Postprocessors](#postprocessors)
- [Output format](#output-format)
- [Examples](#examples)

## Installation

```bash
# Core (text-mode generation)
pip install .

# Document generation (DOCX → PDF via LibreOffice on Linux/Mac)
pip install ".[doc]"

# Document generation (DOCX → PDF via Microsoft Word on Windows)
pip install ".[doc-win]"

# Everything — Linux/Mac
pip install ".[all]"

# Everything — Windows
pip install ".[all-win]"
```

**Python 3.10+ is required.**

> **Note:** DOCX-based generation with `dest_ext="pdf"` or `"jpg"` on Linux / WSL requires **LibreOffice** (a system package, not installable via pip).
> Install it with `sudo apt-get install -y libreoffice` (Ubuntu/Debian/WSL) or `brew install --cask libreoffice` (macOS).
>
> **macOS font note:** Image-based generation looks for `Arial.ttf` or `Helvetica.ttc` in `/Library/Fonts/` and `/System/Library/Fonts/`. These are present on most Macs, but if you see an `OSError: cannot open resource` from Pillow, install a fallback font: `brew install --cask font-dejavu` and re-run.

## CLI

### Basic invocation

```bash
golemator --config examples/example_config.yaml
```

### Options reference

| Flag | Default | Description |
|------|---------|-------------|
| `--config` | *(required)* | Path to YAML config file |
| `--output` | `output/` | Directory to save the dataset |
| `--format` | `parquet` | Output format (`parquet` or `csv`) |
| `--name` | `generated_dataset` | Base name for the output file |

## Python API

### Generating a text dataset (text-mode)

Generates a labelled text dataset (Parquet / CSV) without rendering document images.

```python
from golemator import NerDataGenerator
from golemator.utils.file_ops import load_yaml
from golemator.utils.utils import save_df_as

config = load_yaml("examples/example_config.yaml")
generator = NerDataGenerator(config)
df = generator.generate()
save_df_as(df, file_path="output/", file_format="parquet")
```

### Generating documents (DOCX / PDF / images)

#### Image-based document generation

```python
from golemator import ImageDocumentWrapper
from golemator.utils.file_ops import load_yaml

config = load_yaml("examples/example_config.yaml")
wrapper = ImageDocumentWrapper(config)
wrapper.generate_data_and_documents(dest_ext="pdf", save_folder="output/")
```

See `examples/test.ipynb` for a full walkthrough of the image-based workflow.

#### DOCX-based document generation

```python
import json
from golemator import DocxDocumentWrapper
from golemator.postprocessing.postprocessors import (
    split_pesel_into_digits,
    create_date_splitter,
    create_choice_group_handler,
)

with open("templates/docx_based/ol10_v2/ol_10_entities_v2.json") as f:
    entities_config = json.load(f)

wrapper = DocxDocumentWrapper(
    template_path="templates/docx_based/ol10_v2/ol_10_template_v2.docx",
    entities_config=entities_config,
    dest_ext="docx",            # "docx", "pdf", or "jpg"
    postprocessors=[
        split_pesel_into_digits,
        create_date_splitter("uro"),     # birth date  → day_uro_1, month_uro_1, …
        create_date_splitter(""),        # exam date   → day_1, month_1, …
        create_date_splitter("podpis"),  # signature   → day_podpis_1, …
        create_choice_group_handler(entities_config),
    ],
    empty_prob=0.1,
    use_heuristics=True,
)

wrapper.generate(n_docs=10, output_dir="output/ol10")
```

See `examples/test_docx.ipynb` for a full walkthrough of the DOCX workflow.

## Configuration file reference

Image-based and text-mode generation use a shared YAML configuration file:

```yaml
path_to_templates: templates/image_based   # path to image-based templates directory

document_types:
  - type: de_minimis                        # subfolder name inside path_to_templates
    number_to_generate: 10

use_templates:                             # restrict generation to specific template files
  de_minimis:
    - 'de_minimis_1.txt'

generation_settings:
  probability_to_generate_OCR_Error_rows: 0.0   # 0.0–1.0
```

### `path_to_templates`

Path to the directory containing image-based templates. Each template type should have its own subdirectory (`coordinates/`, `txt/`, `images/`).

### `document_types`

List of document types to generate. Each entry specifies:
- **`type`** - Template name (must match a subfolder in `path_to_templates`)
- **`number_to_generate`** - How many documents of this type to generate

### `use_templates`

Optional filter to restrict generation to specific template files within document types. Keys are document type names, values are lists of template filenames.

### `generation_settings`

Global generation settings:
- **`probability_to_generate_OCR_Error_rows`** - Probability (0.0–1.0) to inject OCR errors into generated values

## Template formats

### Image-based templates (`.txt`)

Plain text files with `{placeholder}` syntax, paired with coordinate JSON files that map each placeholder to a bounding box on the document image:

```
Imię i nazwisko: {imie_nazwisko}
NIP: {nip}
Data: {data}
PESEL: {pesel}
```

Placeholder names must match an entry in `SupportedEntities`. See `golemator/generator/supported_entities.py` for the full list.

Some document types under `templates/image_based/` are **text-only** (no `coordinates/` or `images/` folder). These types produce labelled text datasets but no rendered images. Their `entities.json` is marked with `"_mode": "text-only"` at the top level:

```json
{
    "_mode": "text-only",
    "entities": { ... }
}
```

Text-only types: `barthel`, `formularz_funkcjonowania`, `kupno_sprzedaz`.

### DOCX-based templates (`.docx` + `_entities.json`)

Word documents with `{placeholder}` fields, accompanied by an entities config JSON:

```json
{
    "template_name": "skala_barthel",
    "doc_type": "skala_barthel",
    "entities": {
        "imie_nazwisko_1": "imie_nazwisko_pacjenta",
        "data_1": "data_lekarza"
    },
    "group_of_dependent_entities": {}
}
```

The `entities` dict maps template placeholder → entity name used in metadata. The optional `group_of_dependent_entities` key configures mutually-exclusive checkbox groups (any group name containing `"wybor"` will have exactly one option set to `"X"`).

## Postprocessors

Postprocessors are callables `(data: dict) -> dict` applied after entity generation. Pass them as a list to `NerDataGenerator.generate_doc_data()` or `DocxDocumentWrapper`.

| Function | Description |
|---|---|
| `split_date_into_digits(data, date_prefix="")` | Splits a random date into `{prefix}_day_1`, `{prefix}_month_1`, … digit fields |
| `split_pesel_into_digits(data, pesel_prefix="pesel")` | Generates a valid PESEL and splits it into `pesel_1` … `pesel_11` |
| `combined_date_pesel_postprocessor(data)` | Convenience wrapper applying both of the above |
| `create_date_splitter(key_prefix)` | Factory: returns a splitter using `day_{prefix}_N` key convention (used in DOCX templates) |
| `handle_choice_groups(data, group_config)` | Enforces mutually-exclusive checkbox groups |
| `create_choice_group_handler(entities_config)` | Factory: returns a choice-group handler bound to a loaded entities config |
| `wrke_custom_postprocessor(data)` | Example postprocessor for WRKE-style forms |

## Output format

### Parquet

Default output format. Efficient columnar format suitable for data analysis and machine learning pipelines.

### CSV

Comma-separated values format. Human-readable, compatible with spreadsheet applications.

## Examples

- **Image-based generation**: `examples/test.ipynb` — walkthrough of text and image-based document generation
- **DOCX-based generation**: `examples/test_docx.ipynb` — full guide to filling Word templates with entity data
