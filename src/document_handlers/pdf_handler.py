"""
Обработчик PDF документов
"""

import io
from PyPDF2 import PdfReader
from structlog import get_logger

from .base import BaseDocumentHandler


class PDFHandler(BaseDocumentHandler):
    """Обработчик PDF документов"""
    
    def __init__(self):
        """Инициализация обработчика PDF"""
        self.logger = get_logger(__name__)
    
    def decode(self, binary_data: str, encoding: str = "base64") -> bytes:
        """
        Декодирование данных PDF
        
        Args:
            binary_data: Закодированные данные
            encoding: Тип кодирования
        
        Returns:
            Декодированные байты
        """
        if encoding == "base64":
            return self._decode_base64(binary_data)
        else:
            raise ValueError(f"Неподдерживаемый тип кодирования: {encoding}")
    
    def extract_text(self, binary_data: bytes) -> str:
        """
        Извлечение текста из PDF
        
        Args:
            binary_data: Байты PDF документа
        
        Returns:
            Извлеченный текст
        """
        try:
            # Создание файлового объекта из байтов
            pdf_file = io.BytesIO(binary_data)
            
            # Чтение PDF
            reader = PdfReader(pdf_file)
            
            # Извлечение текста со всех страниц
            text_parts = []
            for page_num, page in enumerate(reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(f"--- Страница {page_num} ---\n{page_text}")
                except Exception as e:
                    self.logger.warning(
                        "Ошибка извлечения текста со страницы",
                        page=page_num,
                        error=str(e),
                    )
            
            full_text = "\n\n".join(text_parts)
            
            self.logger.info(
                "Текст успешно извлечен из PDF",
                pages=len(reader.pages),
                text_length=len(full_text),
            )
            
            return full_text
            
        except Exception as e:
            self.logger.error("Ошибка извлечения текста из PDF", error=str(e))
            raise ValueError(f"Не удалось извлечь текст из PDF: {str(e)}")
    
    def get_metadata(self, binary_data: bytes) -> dict:
        """
        Получение метаданных PDF
        
        Args:
            binary_data: Байты PDF документа
        
        Returns:
            Словарь с метаданными
        """
        try:
            pdf_file = io.BytesIO(binary_data)
            reader = PdfReader(pdf_file)
            
            metadata = {
                "pages": len(reader.pages),
                "size_bytes": len(binary_data),
                "type": "pdf",
            }
            
            # Добавление метаданных из PDF если доступны
            if reader.metadata:
                pdf_metadata = {}
                for key, value in reader.metadata.items():
                    # Убираем префикс '/' из ключей
                    clean_key = key.lstrip('/')
                    pdf_metadata[clean_key] = str(value) if value else None
                
                metadata["pdf_info"] = pdf_metadata
            
            return metadata
            
        except Exception as e:
            self.logger.error("Ошибка получения метаданных PDF", error=str(e))
            return {
                "pages": 0,
                "size_bytes": len(binary_data),
                "type": "pdf",
                "error": str(e),
            }
