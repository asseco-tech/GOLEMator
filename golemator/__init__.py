from golemator.utils.enums import (
    AllowedDrawTypes,
    CoordinatesMode,
    DocumentGeneratorDefaults,
    TickSymbols,
)
from golemator.generator.ner_generator import NerDataGenerator
from golemator.generator.entity_generator import CustomEntityGenerator
from golemator.generator.supported_entities import SupportedEntities
from golemator.generator.ocr_errors import RandomOcrErrorsGenerator
from golemator.document.image.generator import DocumentGenerator
from golemator.document.image.drawer import Drawer
from golemator.document.image.wrapper import ImageDocumentWrapper
from golemator.postprocessing.heuristics import HeuristicPostprocessor
from golemator.postprocessing.postprocessors import (
    combined_date_pesel_postprocessor,
    create_choice_group_handler,
    create_date_splitter,
    handle_choice_groups,
    split_date_into_digits,
    split_pesel_into_digits,
    wrke_custom_postprocessor,
)
from golemator.templates_handler.handler import TemplateHandler
from golemator.utils.utils import (
    read_entities,
    read_templates,
    replace_placeholders,
    stable_hash,
)


def __getattr__(name: str):
    if name == "DocxTemplateFiller":
        from golemator.document.docx.template_filler import DocxTemplateFiller

        return DocxTemplateFiller
    if name == "DocxDocumentWrapper":
        from golemator.document.docx.wrapper import DocxDocumentWrapper

        return DocxDocumentWrapper
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__version__ = "0.2.0"
__all__ = [
    # ── Main entry points ──────────────────────────────────────────────────
    "NerDataGenerator",  # text/CSV/Parquet dataset generator
    "ImageDocumentWrapper",  # image-based PDF generation
    "DocxDocumentWrapper",  # DOCX/PDF/JPG generation
    # ── Lower-level DOCX building blocks ───────────────────────────────────
    "DocxTemplateFiller",
    # ── Postprocessors ─────────────────────────────────────────────────────
    "split_date_into_digits",
    "split_pesel_into_digits",
    "combined_date_pesel_postprocessor",
    "create_date_splitter",
    "handle_choice_groups",
    "create_choice_group_handler",
    "wrke_custom_postprocessor",
    # ── Image-based document building blocks ───────────────────────────────
    "DocumentGenerator",
    "Drawer",
    # ── Advanced / internal ────────────────────────────────────────────────
    "CustomEntityGenerator",
    "SupportedEntities",
    "RandomOcrErrorsGenerator",
    "HeuristicPostprocessor",
    "TemplateHandler",
    # ── Utilities ──────────────────────────────────────────────────────────
    "read_entities",
    "read_templates",
    "replace_placeholders",
    "stable_hash",
    # ── Enums ──────────────────────────────────────────────────────────────
    "AllowedDrawTypes",
    "CoordinatesMode",
    "DocumentGeneratorDefaults",
    "TickSymbols",
]
