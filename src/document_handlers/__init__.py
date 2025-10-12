"""
Обработчики документов
"""

from .base import BaseDocumentHandler
from .pdf_handler import PDFHandler
from .docx_handler import DOCXHandler
from .factory import DocumentHandlerFactory

__all__ = [
    "BaseDocumentHandler",
    "PDFHandler",
    "DOCXHandler",
    "DocumentHandlerFactory",
]
