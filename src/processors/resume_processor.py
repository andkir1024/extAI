"""
Процессор для обработки резюме
"""

from .base import BaseProcessor


class ResumeProcessor(BaseProcessor):
    """Процессор команды process_resume_ai"""
    
    async def process(self, payload: dict, id_request: str) -> dict:
        """
        Обработка резюме
        
        Args:
            payload: Данные резюме
            id_request: ID запроса
        
        Returns:
            Результат обработки
        """
        self.logger.info("Начало обработки резюме", id_request=id_request)
        
        # Валидация обязательных полей
        required_fields = ["resume_binary", "type_document"]
        if not self._validate_payload(payload, required_fields):
            return self._create_response(
                id_request=id_request,
                command="process_resume_ai",
                reply="Ошибка: отсутствуют обязательные поля",
                additional_data={"error": "Невалидный payload"},
            )
        
        # Извлечение данных
        resume_binary = payload.get("resume_binary")
        doc_type = payload.get("type_document", "unknown")
        encoding = payload.get("encoding", "base64")
        description = payload.get("description", "")
        size_bytes = payload.get("size_bytes", 0)
        
        self.logger.info(
            "Данные резюме",
            doc_type=doc_type,
            size_bytes=size_bytes,
        )
        
        # Обработка документа
        doc_result = self._process_document(resume_binary, doc_type, encoding)
        
        if not doc_result.get("success"):
            self.logger.error(
                "Ошибка обработки документа резюме",
                error=doc_result.get("error"),
            )
            return self._create_response(
                id_request=id_request,
                command="process_resume_ai",
                reply="Ошибка обработки документа",
                additional_data={
                    "error": doc_result.get("error"),
                    "doc_type": doc_type,
                },
            )
        
        # Формирование дополнительных данных
        additional_data = {
            "description": description,
            "document_text": doc_result.get("text", ""),
            "document_metadata": doc_result.get("metadata", {}),
            "processed": True,
        }
        
        self.logger.info(
            "Резюме успешно обработано",
            id_request=id_request,
            text_length=len(doc_result.get("text", "")),
        )
        
        # Создание ответа (пока с заглушкой)
        return self._create_response(
            id_request=id_request,
            command="process_resume_ai",
            reply="пусто",
            additional_data=additional_data,
        )
