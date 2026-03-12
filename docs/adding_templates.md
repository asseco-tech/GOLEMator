# Adding New Templates

## Table of contents

- [Overview](#overview)
- [Directory Structure](#directory-structure)
- [Image-Based Templates](#image-based-templates)
  - [Directory Structure](#directory-structure-1)
  - [Coordinate Definition (JSON)](#coordinate-definition-json)
  - [Field Types](#field-types)
  - [Field Type Examples](#field-type-examples)
  - [Template Text File](#template-text-file)
  - [Image Files](#image-files)
  - [Example](#example)
- [DOCX-Based Templates](#docx-based-templates)
  - [Directory Structure](#directory-structure-2)
  - [Configuration File (JSON)](#configuration-file-json)
  - [Grouped Dependent Entities](#grouped-dependent-entities)
  - [Placeholder Syntax](#placeholder-syntax)
  - [Preparing Your DOCX Template](#preparing-your-docx-template)
  - [Common Issues](#common-issues)

## Overview

Adding new templates is a crucial step in GOLEMATOR, as the entire system is built around template-based document generation. GOLEMATOR supports two types of template generators:

1. **Image-based generator** - for scanned documents and images
2. **DOCX-based generator** - for Microsoft Word documents

## Directory Structure

Templates are located in:
- **Image-based templates**: `golemator/document/image`
- **DOCX-based templates**: `golemator/document/docx`

---

## Image-Based Templates

Image-based templates are used for generating documents from scanned images or PDFs. They require coordinate mappings and placeholder definitions.

### Directory Structure

For each new image-based template, create the following folder structure:

```
templates/image_based/{template_name}/
├── coordinates/
│   └── coordinates.json
├── txt/
│   └── template.txt
└── images/
    ├── page_0.png
    ├── page_1.png
    └── ...
```

### Coordinate Definition (JSON)

The `coordinates.json` file defines the locations and types of fields on your document using coordinates extracted from a graphics program (e.g., Paint, image editor).

**Basic Structure:**

Each field is defined with its bounding box coordinates. Coordinates start from the top-left corner (x1, y1) and end at the bottom-right corner (x2, y2). Pages are numbered starting from 0.

```json
{
    "name": "field_name",
    "coordinates": [x1, y1, x2, y2],
    "type": "text",
    "page_number": 0
}
```

### Field Types

The following field types are supported:

- **`text`** - Simple text field. Generates the specified entity value in this location.
- **`choice`** - Choice field. Randomly selects one option from a list of predefined choices.
- **`rectangles`** - Rectangle-based field. Divides a sequence of characters into individual cells, with each rectangle representing one character position.
- **`complex`** - Complex field. Allows nested structure with subfields (e.g., dates broken into day, month, year).
- **`list`** - Container field. Holds multiple subfield definitions (e.g., `text`, `choice`, `complex`) so you can include several entities together; it does not imply they will be rendered inside a single bounding box.
- **`empty`** - Empty field. Generates no content; used as a blank option in choice fields.

### Field Type Examples

**Simple Text Field:**
```json
{
    "name": "applicant_name",
    "coordinates": [50, 100, 400, 130],
    "type": "text",
    "page_number": 0
}
```

**Choice Field (Random Selection):**

A choice field randomly selects one of the available options and generates the corresponding content at that location. Each option has its own coordinates and type.

```json
{
    "name": "approval_status",
    "type": "choice",
    "options": [
        {
            "option": "YES",
            "coordinates": [200, 575, 244, 611],
            "name": "tick_mark",
            "type": "text",
            "page_number": 0
        },
        {
            "option": "NO",
            "coordinates": [],
            "name": "empty_box",
            "type": "empty",
            "page_number": 0
        }
    ]
}
```

**Choice Field Properties:**

- **`options`** - Array of choices to randomly select from
  - **`option`** - Label/identifier for this choice
  - **`coordinates`** - Location of this option on the document
  - **`name`** - Entity name to generate (only the names in options matter, not the parent name)
  - **`type`** - Type of content to generate (can be any available field type):
    - **`text`** - Generates an entity value (e.g., a checkmark or text)
    - **`empty`** - Generates nothing; leaves the area blank
    - **`rectangles`** - Rectangle-based field with character cells
    - **`complex`** - Nested structure with subfields
    - **`list`** - Multiple entities in one location

Only one option from the list will be randomly selected and generated in the document.

**Complex Field with Subfields (Date Example):**

This example breaks a date into day, month, and year using rectangle-based cells:

```json
{
    "name": "date",
    "coordinates": [145, 161, 585, 202],
    "type": "complex",
    "page_number": 0,
    "subfields": [
        {
            "name": "day",
            "coordinates": [145, 161, 230, 202],
            "type": "rectangles",
            "n_rectangles": 2,
            "char_range": [8, 10],
            "page_number": 0
        },
        {
            "name": "month",
            "coordinates": [278, 161, 366, 202],
            "type": "rectangles",
            "n_rectangles": 2,
            "char_range": [5, 6],
            "page_number": 0
        },
        {
            "name": "year",
            "coordinates": [408, 161, 586, 202],
            "type": "rectangles",
            "n_rectangles": 4,
            "char_range": [0, 3],
            "page_number": 0
        }
    ]
}
```

In this example:
- `n_rectangles`: Number of cells in the rectangle field
- `char_range`: Which characters from the generated value should be placed in this subfield

### Template Text File

Create a `template.txt` file containing the document text with placeholders for each field:

```txt
Applicant Name: {applicant_name}
Date of Application: {date}
Approval Status: {approval_status}
```

Placeholders follow the format `{field_name}` and must match the `name` property in your coordinates.json file.

### Image Files

Include PNG images of each page of your template in the `images/` folder:
- `page_0.png` - First page
- `page_1.png` - Second page
- etc.

### Example

A complete example is provided in: `templates/image_based/de_minimis/`

---

## DOCX-Based Templates

DOCX-based templates are used for generating Word documents. They require a JSON configuration file and a template DOCX file.

### Directory Structure

For each new DOCX-based template, create the following:

```
templates/docx_based/{template_name}/
├── {template_name}_entities.json
└── {template_name}_template.docx
```

### Configuration File (JSON)

Create a JSON configuration file that maps entities to placeholders in your DOCX template:

```json
{
    "template_name": "my_template",
    "doc_type": "form_type",
    "entities": {
        "applicant_name": "Applicant Name",
        "application_date": "Application Date",
        "applicant_id": "Applicant ID"
    },
    "group_of_dependent_entities": {
    }
}
```

**Configuration Properties:**

- **`template_name`** - Name of your template (must match the DOCX filename)
- **`doc_type`** - Type of document (used for classification and filtering)
- **`entities`** - Dictionary mapping entity keys to display names
  - Keys should match entity generators (built-in or custom)
  - Values are human-readable names for reference
- **`group_of_dependent_entities`** - Groups of related entities (detailed below)

### Grouped Dependent Entities

Use this section to group entities that should be generated together, such as date components or optional choice fields.

**Date Grouping (Example):**

```json
"group_of_dependent_entities": {
    "date_signature": [
        "day_1",
        "day_2",
        "month_1",
        "month_2",
        "year_1",
        "year_2",
        "year_3",
        "year_4"
    ]
}
```

This groups date components (8 separate boxes: 2 for day, 2 for month, 4 for year). Each generated value occupies one box.

**Choice Grouping (Example):**

```json
"group_of_dependent_entities": {
    "choice_group_1": [
        "X_1_1",
        "X_1_2"
    ]
}
```

When the key starts with `choice_group_`, the generator randomly selects one value from the list. Entities starting with `X_` generate checkbox marks (✓, ✕, etc.).

### Placeholder Syntax

In your DOCX file, insert placeholders using the format `{entity_key}`:

```
Applicant: {applicant_name}
Date: {application_date}
ID: {applicant_id}
```

Notes:
- Place placeholders at the document's root level or at most one level deep within text fields. Do not nest a `text`-type placeholder inside another `text` placeholder — nested text fields will not work.
- Ensure placeholder names exactly match the keys defined in the template's `entities` config.

### Preparing Your DOCX Template

1. Create or open your Word document
2. Identify all fields that should be filled dynamically
3. Replace field values with `{placeholder}` syntax
4. Define the mapping in the JSON configuration file
5. Save the document in UTF-8 compatible format

### Common Issues

- **Typos in placeholders**: Ensure placeholder names match exactly with keys in the `entities` section
- **Whitespace in Word files**: Remove unnecessary whitespace around placeholders
- **Mismatched filenames**: The template_name in JSON must exactly match the DOCX filename (without .docx extension)