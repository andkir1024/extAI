"""
Фабрика обработчиков документов
"""

from typing import Dict, Type
from structlog import get_logger

from .base import BaseDocumentHandler
from .pdf_handler import PDFHandler
from .docx_handler import DOCXHandler


class DocumentHandlerFactory:
    """Фабрика для создания обработчиков документов"""
    
    _handlers: Dict[str, Type[BaseDocumentHandler]] = {
        "pdf": PDFHandler,
        "docx": DOCXHandler,
        "doc": DOCXHandler,  # DOC обрабатывается как DOCX
    }
    
    _logger = get_logger(__name__)
    
    @classmethod
    def register_handler(
        cls,
        doc_type: str,
        handler_class: Type[BaseDocumentHandler],
    ) -> None:
        """
        Регистрация нового обработчика документов
        
        Args:
            doc_type: Тип документа (расширение)
            handler_class: Класс обработчика
        """
        cls._handlers[doc_type.lower()] = handler_class
        cls._logger.info(
            "Зарегистрирован новый обработчик",
            doc_type=doc_type,
            handler=handler_class.__name__,
        )
    
    @classmethod
    def get_handler(cls, doc_type: str) -> BaseDocumentHandler:
        """
        Получение обработчика по типу документа
        
        Args:
            doc_type: Тип документа
        
        Returns:
            Экземпляр обработчика документа
        
        Raises:
            ValueError: Если обработчик для типа не найден
        """
        doc_type_lower = doc_type.lower()
        
        if doc_type_lower not in cls._handlers:
            cls._logger.error(
                "Обработчик не найден",
                doc_type=doc_type,
                available_types=list(cls._handlers.keys()),
            )
            raise ValueError(
                f"Обработчик для типа '{doc_type}' не найден. "
                f"Доступные типы: {', '.join(cls._handlers.keys())}"
            )
        
        handler_class = cls._handlers[doc_type_lower]
        handler = handler_class()
        
        cls._logger.debug(
            "Создан обработчик документа",
            doc_type=doc_type,
            handler=handler_class.__name__,
        )
        
        return handler
    
    @classmethod
    def get_supported_types(cls) -> list:
        """
        Получение списка поддерживаемых типов документов
        
        Returns:
            Список поддерживаемых типов
        """
        return list(cls._handlers.keys())
    
    @classmethod
    def is_supported(cls, doc_type: str) -> bool:
        """
        Проверка поддержки типа документа
        
        Args:
            doc_type: Тип документа
        
        Returns:
            True если тип поддерживается
        """
        return doc_type.lower() in cls._handlers
