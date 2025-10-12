"""
Тесты для обработчиков документов
"""

import pytest
import base64
from src.document_handlers.factory import DocumentHandlerFactory
from src.document_handlers.pdf_handler import PDFHandler
from src.document_handlers.docx_handler import DOCXHandler


class TestDocumentHandlerFactory:
    """Тесты для фабрики обработчиков документов"""
    
    def test_get_pdf_handler(self):
        """Тест получения PDF обработчика"""
        handler = DocumentHandlerFactory.get_handler("pdf")
        assert isinstance(handler, PDFHandler)
    
    def test_get_docx_handler(self):
        """Тест получения DOCX обработчика"""
        handler = DocumentHandlerFactory.get_handler("docx")
        assert isinstance(handler, DOCXHandler)
    
    def test_get_doc_handler(self):
        """Тест получения DOC обработчика (должен вернуть DOCX)"""
        handler = DocumentHandlerFactory.get_handler("doc")
        assert isinstance(handler, DOCXHandler)
    
    def test_unsupported_type(self):
        """Тест неподдерживаемого типа документа"""
        with pytest.raises(ValueError):
            DocumentHandlerFactory.get_handler("unknown")
    
    def test_is_supported(self):
        """Тест проверки поддержки типа"""
        assert DocumentHandlerFactory.is_supported("pdf") is True
        assert DocumentHandlerFactory.is_supported("docx") is True
        assert DocumentHandlerFactory.is_supported("unknown") is False
    
    def test_get_supported_types(self):
        """Тест получения списка поддерживаемых типов"""
        types = DocumentHandlerFactory.get_supported_types()
        assert "pdf" in types
        assert "docx" in types
        assert "doc" in types


class TestPDFHandler:
    """Тесты для PDF обработчика"""
    
    def test_decode_base64(self):
        """Тест декодирования base64"""
        handler = PDFHandler()
        test_data = "test data"
        encoded = base64.b64encode(test_data.encode()).decode()
        decoded = handler.decode(encoded, "base64")
        assert decoded == test_data.encode()
    
    def test_decode_invalid_encoding(self):
        """Тест неподдерживаемого кодирования"""
        handler = PDFHandler()
        with pytest.raises(ValueError):
            handler.decode("data", "invalid")


class TestDOCXHandler:
    """Тесты для DOCX обработчика"""
    
    def test_decode_base64(self):
        """Тест декодирования base64"""
        handler = DOCXHandler()
        test_data = "test data"
        encoded = base64.b64encode(test_data.encode()).decode()
        decoded = handler.decode(encoded, "base64")
        assert decoded == test_data.encode()
    
    def test_decode_invalid_encoding(self):
        """Тест неподдерживаемого кодирования"""
        handler = DOCXHandler()
        with pytest.raises(ValueError):
            handler.decode("data", "invalid")
