"""DOCX-based document generation pipeline.

Imports are deferred so that the ``python-docx`` optional dependency is not
required when only the core (text / image) functionality is used.
"""


def __getattr__(name: str):
    if name == "DocxTemplateFiller":
        from golemator.document.docx.template_filler import DocxTemplateFiller

        return DocxTemplateFiller
    if name == "DocxDocumentWrapper":
        from golemator.document.docx.wrapper import DocxDocumentWrapper

        return DocxDocumentWrapper
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["DocxTemplateFiller", "DocxDocumentWrapper"]
