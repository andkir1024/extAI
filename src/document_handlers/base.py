"""
Базовый класс для обработчиков документов
"""

from abc import ABC, abstractmethod
import base64
from typing import Optional


class BaseDocumentHandler(ABC):
    """Базовый класс для обработки документов"""
    
    @abstractmethod
    def decode(self, binary_data: str, encoding: str = "base64") -> bytes:
        """
        Декодирование данных документа
        
        Args:
            binary_data: Закодированные данные документа
            encoding: Тип кодирования (по умолчанию base64)
        
        Returns:
            Декодированные байты
        """
        pass
    
    @abstractmethod
    def extract_text(self, binary_data: bytes) -> str:
        """
        Извлечение текста из документа
        
        Args:
            binary_data: Байты документа
        
        Returns:
            Извлеченный текст
        """
        pass
    
    @abstractmethod
    def get_metadata(self, binary_data: bytes) -> dict:
        """
        Получение метаданных документа
        
        Args:
            binary_data: Байты документа
        
        Returns:
            Словарь с метаданными
        """
        pass
    
    def process_document(
        self,
        binary_data: str,
        encoding: str = "base64",
    ) -> dict:
        """
        Полная обработка документа
        
        Args:
            binary_data: Закодированные данные документа
            encoding: Тип кодирования
        
        Returns:
            Словарь с результатами обработки
        """
        try:
            # Декодирование
            decoded_data = self.decode(binary_data, encoding)
            
            # Извлечение текста
            text = self.extract_text(decoded_data)
            
            # Получение метаданных
            metadata = self.get_metadata(decoded_data)
            
            return {
                "success": True,
                "text": text,
                "metadata": metadata,
                "error": None,
            }
            
        except Exception as e:
            return {
                "success": False,
                "text": "",
                "metadata": {},
                "error": str(e),
            }
    
    def _decode_base64(self, data: str) -> bytes:
        """
        Декодирование base64
        
        Args:
            data: Base64 строка
        
        Returns:
            Декодированные байты
        """
        try:
            return base64.b64decode(data)
        except Exception as e:
            raise ValueError(f"Ошибка декодирования base64: {str(e)}")
