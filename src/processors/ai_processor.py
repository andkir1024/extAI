"""
Процессор для общих AI команд
"""

from .base import BaseProcessor


class AIProcessor(BaseProcessor):
    """Процессор команды process_ai"""
    
    async def process(self, payload: dict, id_request: str) -> dict:
        """
        Обработка общей AI команды
        
        Args:
            payload: Данные команды
            id_request: ID запроса
        
        Returns:
            Результат обработки
        """
        self.logger.info("Начало обработки AI команды", id_request=id_request)
        
        # Валидация обязательных полей
        required_fields = ["description"]
        if not self._validate_payload(payload, required_fields):
            return self._create_response(
                id_request=id_request,
                command="process_ai",
                reply="Ошибка: отсутствуют обязательные поля",
                additional_data={"error": "Невалидный payload"},
            )
        
        # Извлечение данных
        description = payload.get("description", "")
        
        self.logger.info(
            "Данные AI команды",
            description_length=len(description),
        )
        
        # Формирование дополнительных данных
        additional_data = {
            "description": description,
            "processed": True,
            "payload_keys": list(payload.keys()),
        }
        
        # Если в payload есть другие ключи, добавляем их
        for key, value in payload.items():
            if key != "description":
                additional_data[key] = value
        
        self.logger.info(
            "AI команда успешно обработана",
            id_request=id_request,
        )
        
        # Создание ответа (пока с заглушкой)
        return self._create_response(
            id_request=id_request,
            command="process_ai",
            reply="пусто",
            additional_data=additional_data,
        )
