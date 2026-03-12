from golemator.document.image.generator import DocumentGenerator
from golemator.document.image.drawer import Drawer
from golemator.document.image.wrapper import ImageDocumentWrapper


def __getattr__(name: str):
    if name == "DocxTemplateFiller":
        from golemator.document.docx.template_filler import DocxTemplateFiller

        return DocxTemplateFiller
    if name == "DocxDocumentWrapper":
        from golemator.document.docx.wrapper import DocxDocumentWrapper

        return DocxDocumentWrapper
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "DocumentGenerator",
    "Drawer",
    "ImageDocumentWrapper",
    "DocxTemplateFiller",
    "DocxDocumentWrapper",
]
