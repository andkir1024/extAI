"""
Обработчик DOCX документов
"""

import io
from docx import Document
from structlog import get_logger

from .base import BaseDocumentHandler


class DOCXHandler(BaseDocumentHandler):
    """Обработчик DOCX документов"""
    
    def __init__(self):
        """Инициализация обработчика DOCX"""
        self.logger = get_logger(__name__)
    
    def decode(self, binary_data: str, encoding: str = "base64") -> bytes:
        """
        Декодирование данных DOCX
        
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
        Извлечение текста из DOCX
        
        Args:
            binary_data: Байты DOCX документа
        
        Returns:
            Извлеченный текст
        """
        try:
            # Создание файлового объекта из байтов
            docx_file = io.BytesIO(binary_data)
            
            # Чтение DOCX
            doc = Document(docx_file)
            
            # Извлечение текста из параграфов
            text_parts = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Извлечение текста из таблиц
            for table in doc.tables:
                for row in table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        text_parts.append(" | ".join(row_text))
            
            full_text = "\n".join(text_parts)
            
            self.logger.info(
                "Текст успешно извлечен из DOCX",
                paragraphs=len(doc.paragraphs),
                tables=len(doc.tables),
                text_length=len(full_text),
            )
            
            return full_text
            
        except Exception as e:
            self.logger.error("Ошибка извлечения текста из DOCX", error=str(e))
            raise ValueError(f"Не удалось извлечь текст из DOCX: {str(e)}")
    
    def get_metadata(self, binary_data: bytes) -> dict:
        """
        Получение метаданных DOCX
        
        Args:
            binary_data: Байты DOCX документа
        
        Returns:
            Словарь с метаданными
        """
        try:
            docx_file = io.BytesIO(binary_data)
            doc = Document(docx_file)
            
            metadata = {
                "paragraphs": len(doc.paragraphs),
                "tables": len(doc.tables),
                "size_bytes": len(binary_data),
                "type": "docx",
            }
            
            # Добавление core properties если доступны
            if doc.core_properties:
                core_props = {}
                try:
                    if doc.core_properties.author:
                        core_props["author"] = doc.core_properties.author
                    if doc.core_properties.title:
                        core_props["title"] = doc.core_properties.title
                    if doc.core_properties.subject:
                        core_props["subject"] = doc.core_properties.subject
                    if doc.core_properties.created:
                        core_props["created"] = str(doc.core_properties.created)
                    if doc.core_properties.modified:
                        core_props["modified"] = str(doc.core_properties.modified)
                    
                    if core_props:
                        metadata["document_info"] = core_props
                except Exception as e:
                    self.logger.warning(
                        "Не удалось извлечь core properties",
                        error=str(e),
                    )
            
            return metadata
            
        except Exception as e:
            self.logger.error("Ошибка получения метаданных DOCX", error=str(e))
            return {
                "paragraphs": 0,
                "tables": 0,
                "size_bytes": len(binary_data),
                "type": "docx",
                "error": str(e),
            }
