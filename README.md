# GOLEMator

Synthetic NER training data generator for Polish administrative documents.

Golemator fills document templates with realistic fake data (names, dates, NIP numbers, PESELs, addresses, …) and produces labelled datasets ready for training Named Entity Recognition models. It supports three generation modes: **text-mode** (filling `.txt` templates to produce labelled Parquet / CSV datasets), **image-based** (drawing text over scanned document images) and **DOCX-based** (filling Word templates and converting to PDF/JPG).

---

## Features

- **50+ entity types** — Polish-specific (PESEL, NIP, REGON, addresses, …) plus generic (dates, money amounts, names)
- **Text-mode generation** — fills `.txt` templates and outputs a labelled Parquet / CSV dataset
- **Image-based document generation** — draws filled text at exact coordinates over scanned document images, exports PDF / JPG
- **DOCX-based document generation** — fills `.docx` Word templates with `{placeholder}` fields, converts to PDF / JPG
- **Heuristic post-processing, OCR simulation & postprocessor utilities** — normalises dates, money amounts, NIP numbers, and company names; can optionally corrupt generated values to mimic OCR output; includes PESEL/date digit splitting, mutually-exclusive checkbox groups, and custom form postprocessors
- **CLI and Python API**

---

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

Python 3.10+ is required.

> **Note:** DOCX-based generation with `dest_ext="pdf"` or `"jpg"` on Linux / WSL requires **LibreOffice** (a system package, not installable via pip).
> Install it with `sudo apt-get install -y libreoffice` (Ubuntu/Debian/WSL) or `brew install --cask libreoffice` (macOS).
>
> **macOS font note:** Image-based generation looks for `Arial.ttf` or `Helvetica.ttc` in `/Library/Fonts/` and `/System/Library/Fonts/`. These are present on most Macs, but if you see an `OSError: cannot open resource` from Pillow, install a fallback font: `brew install --cask font-dejavu` and re-run.

---

## Quick start

### CLI

```bash
golemator --config examples/example_config.yaml
```

Options:

| Flag | Default | Description |
|------|---------|-------------|
| `--config` | *(required)* | Path to YAML config file |
| `--output` | `output/` | Directory to save the dataset |
| `--format` | `parquet` | Output format (`parquet` or `csv`) |
| `--name` | `generated_dataset` | Base name for the output file |

### Python API — text-mode generation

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

### Python API — image-based document generation

```python
from golemator import ImageDocumentWrapper
from golemator.utils.file_ops import load_yaml

config = load_yaml("examples/example_config.yaml")
wrapper = ImageDocumentWrapper(config)
wrapper.generate_data_and_documents(dest_ext="pdf", save_folder="output/")
```

See `examples/test.ipynb` for a full walkthrough of the image-based workflow.

### Python API — DOCX-based document generation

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

---

## Config file (image-based and text-mode generation)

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

---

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

---

## Postprocessors

Postprocessors are callables `(data: dict) -> dict` applied after entity generation. Pass them as a list to `NerDataGenerator.generate_doc_data()` or `DocxDocumentWrapper`.

| Function | Description |
|---|---|
| `split_date_into_digits(data, date_prefix="")` | Splits a generated date into individual digit fields using the `{prefix}_day_N`, `{prefix}_month_N`, `{prefix}_year_N` convention |
| `split_pesel_into_digits(data, pesel_prefix="pesel")` | Generates a valid PESEL and splits it into single-digit fields `pesel_1` … `pesel_11` |
| `combined_date_pesel_postprocessor(data)` | Convenience wrapper applying both of the above |
| `create_date_splitter(key_prefix)` | Factory: returns a splitter using `day_{prefix}_N` key convention (used in DOCX templates) |
| `handle_choice_groups(data, group_config)` | Enforces mutually-exclusive checkbox groups |
| `create_choice_group_handler(entities_config)` | Factory: returns a choice-group handler bound to a loaded entities config |
| `wrke_custom_postprocessor(data)` | Example postprocessor for WRKE-style forms |

---

## Project structure

```
golemator/
├── golemator/
│   ├── __init__.py
│   ├── cli.py
│   ├── data/
│   │   └── default_possible_entities.json
│   ├── document/
│   │   ├── image/              # image-based pipeline
│   │   │   ├── generator.py    # DocumentGenerator
│   │   │   ├── drawer.py       # Drawer
│   │   │   └── wrapper.py      # ImageDocumentWrapper
│   │   └── docx/               # DOCX pipeline
│   │       ├── template_filler.py  # DocxTemplateFiller
│   │       └── wrapper.py          # DocxDocumentWrapper
│   ├── generator/              # entity generators and NER data generator
│   ├── postprocessing/         # heuristic post-processors and postprocessor utilities
│   ├── templates_handler/      # template validation and entity extraction
│   └── utils/                  # enums, config, file operations, logging
├── templates/
│   ├── image_based/            # image-based templates (txt, coordinates, images)
│   │   ├── _orphans/           # unmatched background images (no coordinate config)
│   │   ├── barthel/
│   │   ├── de_minimis/         # coordinates/ + images/ + txt/
│   │   ├── formularz_funkcjonowania/
│   │   └── kupno_sprzedaz/
│   └── docx_based/             # DOCX templates (one subfolder per template set)
│       ├── skala_barthel/      # *_entities.json + *_template.docx pairs
│       ├── ol10/
│       ├── ol10_v2/
│       ├── …
│       └── _orphans/           # unmatched / superseded files
├── examples/
│   ├── example_config.yaml     # image-based generation config
│   ├── test.ipynb              # image-based generation walkthrough
│   └── test_docx.ipynb         # DOCX-based generation walkthrough
├── pyproject.toml
└── README.md
```

---

## Common issues

### `OSError: [Errno 2] No such file or directory` during `pip install` on Windows

`jupyterlab` (a dependency of `jupyter`) includes static files with very long paths that exceed Windows' 260-character limit. You may see an error like:

```
ERROR: Could not install packages due to an OSError: [Errno 2] No such file or directory: '...\jupyterlab\...\vendors-node_modules_...'
HINT: This error might have occurred since this system does not have Windows Long Path support enabled.
```

**Fix:** enable Windows Long Path support (requires an admin PowerShell):

```powershell
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
```

Restart the terminal and retry the install.

---

## License

Apache 2.0 — see [LICENSE](LICENSE).
