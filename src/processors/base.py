"""
Базовый класс для процессоров команд
"""

from abc import ABC, abstractmethod
from typing import Optional
from structlog import get_logger

from ..document_handlers.factory import DocumentHandlerFactory


class BaseProcessor(ABC):
    """Базовый класс для обработки команд"""
    
    def __init__(self):
        """Инициализация процессора"""
        self.logger = get_logger(self.__class__.__name__)
        self.document_factory = DocumentHandlerFactory
    
    @abstractmethod
    async def process(self, payload: dict, id_request: str) -> dict:
        """
        Обработка команды
        
        Args:
            payload: Данные команды
            id_request: ID запроса
        
        Returns:
            Результат обработки
        """
        pass
    
    def _create_response(
        self,
        id_request: str,
        command: str,
        reply: str = "пусто",
        additional_data: Optional[dict] = None,
    ) -> dict:
        """
        Формирование ответа
        
        Args:
            id_request: ID запроса
            command: Команда, на которую отвечаем
            reply: Результат обработки
            additional_data: Дополнительные данные
        
        Returns:
            Структурированный ответ
        """
        return {
            "command": "reply_from",
            "command_reply": command,
            "id_request": id_request,
            "payload": {
                "reply": reply,
                "additional_data": additional_data or "пусто",
            }
        }
    
    def _process_document(
        self,
        binary_data: str,
        doc_type: str,
        encoding: str = "base64",
    ) -> dict:
        """
        Обработка документа
        
        Args:
            binary_data: Закодированные данные документа
            doc_type: Тип документа
            encoding: Тип кодирования
        
        Returns:
            Результат обработки документа
        """
        try:
            # Проверка поддержки типа документа
            if not self.document_factory.is_supported(doc_type):
                self.logger.warning(
                    "Неподдерживаемый тип документа",
                    doc_type=doc_type,
                    supported=self.document_factory.get_supported_types(),
                )
                return {
                    "success": False,
                    "error": f"Неподдерживаемый тип документа: {doc_type}",
                }
            
            # Получение обработчика
            handler = self.document_factory.get_handler(doc_type)
            
            # Обработка документа
            result = handler.process_document(binary_data, encoding)
            
            if result["success"]:
                self.logger.info(
                    "Документ успешно обработан",
                    doc_type=doc_type,
                    text_length=len(result["text"]),
                )
            else:
                self.logger.error(
                    "Ошибка обработки документа",
                    doc_type=doc_type,
                    error=result["error"],
                )
            
            return result
            
        except Exception as e:
            self.logger.error(
                "Исключение при обработке документа",
                doc_type=doc_type,
                error=str(e),
            )
            return {
                "success": False,
                "error": str(e),
            }
    
    def _validate_payload(self, payload: dict, required_fields: list) -> bool:
        """
        Валидация payload
        
        Args:
            payload: Данные для валидации
            required_fields: Список обязательных полей
        
        Returns:
            True если payload валиден
        """
        missing_fields = [
            field for field in required_fields
            if field not in payload
        ]
        
        if missing_fields:
            self.logger.error(
                "Отсутствуют обязательные поля в payload",
                missing=missing_fields,
                required=required_fields,
            )
            return False
        
        return True
