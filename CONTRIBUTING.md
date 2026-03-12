# Contributing to Golemator

Thank you for your interest in contributing. This document covers how to set up
a development environment, how to add new entity types and templates, and how to submit changes.

---

## Development environment

### Prerequisites

- Python 3.10+
- [Git](https://git-scm.com/)

### Setup

```bash
git clone https://github.com/your-org/golemator.git
cd golemator

# Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

# Install in editable mode with all optional dependencies
pip install -e ".[all]"       # Linux / macOS
pip install -e ".[all-win]"   # Windows (includes pywin32 for COM-based PDF export)
```

---

## Project layout

```
golemator/
├── golemator/
│   ├── __init__.py
│   ├── cli.py
│   ├── data/                        # bundled JSON assets
│   ├── document/                    # DOCX / PDF / image generation
│   ├── generator/                   # entity generators + NER pipeline
│   ├── postprocessing/              # heuristic value normalisation
│   ├── templates_handler/           # template validation and parsing
│   └── utils/                       # enums, config, file operations, logging
├── templates/                       # document templates (user-supplied)
├── examples/
│   ├── example_config.yaml          # image-based generation config
│   ├── test.ipynb                   # image-based generation walkthrough
│   └── test_docx.ipynb              # DOCX-based generation walkthrough
├── pyproject.toml
└── README.md
```

---

## Adding a new entity type

See [docs/adding_entities.md](docs/adding_entities.md) for a detailed guide with examples.

In short:

1. **Register the entity in `SupportedEntities`** — `golemator/generator/supported_entities.py`
2. **Implement the generator method** on `CustomEntityGenerator` — `golemator/generator/entity_generator.py`
   - *Faker-based:* use `CustomEntityGenerator.fake` (Polish locale)
   - *Custom Python logic:* use `random`, `string`, etc. for simple computed values
   - *Fixed vocabulary:* add key to `PossibleValuesKeys` (`golemator/utils/enums.py`) and values to `golemator/data/default_possible_entities.json`
3. **Add OCR error rules** (optional) — `golemator/generator/ocr_errors.py`
4. **Add post-processing heuristics** (optional) — `golemator/postprocessing/heuristics.py`
5. **Rebuild** — `pip install -e ".[all]"` (or `".[all-win]"` on Windows)

---

## Adding new templates

See [docs/adding_templates.md](docs/adding_templates.md) for a detailed guide.

In short:

- **Image-based templates** — create a subfolder under `templates/image_based/` with `coordinates/`, `txt/`, and `images/` directories
- **DOCX-based templates** — create a subfolder under `templates/docx_based/` with a `.docx` template and a `_entities.json` config

---

## Submitting a pull request

1. Fork the repository and create a feature branch:
   ```bash
   git checkout -b feat/my-new-entity
   ```

2. Make your changes, following the existing code style.

3. Open a pull request against `main`. In the PR description, include:
   - What entity/feature was added or changed
   - Example placeholder name(s)
   - Any relevant test output

---

## Reporting bugs

Open an issue on GitHub with:
- A minimal reproducible example (config + template)
- The full error traceback
- Your Python version and operating system
