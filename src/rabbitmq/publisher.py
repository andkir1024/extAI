"""
Publisher для отправки ответов в RabbitMQ
"""

import json
from typing import Optional
import aio_pika
from structlog import get_logger

from .connection import RabbitMQConnection


class AsyncPublisher:
    """Асинхронный publisher для RabbitMQ"""
    
    def __init__(self, connection: RabbitMQConnection):
        """
        Инициализация publisher
        
        Args:
            connection: Менеджер подключения к RabbitMQ
        """
        self.connection = connection
        self.logger = get_logger(__name__)
    
    async def publish_reply(
        self,
        response: dict,
        retry_count: int = 3,
    ) -> bool:
        """
        Отправка ответа в очередь replies
        
        Args:
            response: Данные ответа для отправки
            retry_count: Количество попыток отправки
        
        Returns:
            True если отправка успешна
        """
        for attempt in range(retry_count):
            try:
                # Сериализация в JSON
                message_body = json.dumps(response, ensure_ascii=False)
                
                # Создание сообщения
                message = aio_pika.Message(
                    body=message_body.encode(),
                    content_type="application/json",
                    delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                )
                
                # Отправка в replies exchange
                await self.connection.exchanges["replies"].publish(
                    message,
                    routing_key=self.connection.config.routing_key_reply,
                )
                
                self.logger.info(
                    "Ответ успешно отправлен",
                    command=response.get("command"),
                    command_reply=response.get("command_reply"),
                    id_request=response.get("id_request"),
                    attempt=attempt + 1,
                )
                
                return True
                
            except Exception as e:
                self.logger.error(
                    "Ошибка отправки ответа",
                    error=str(e),
                    attempt=attempt + 1,
                    max_attempts=retry_count,
                )
                
                if attempt < retry_count - 1:
                    self.logger.info(f"Повторная попытка отправки через 1 секунду")
                    await self._wait_before_retry()
                else:
                    self.logger.error(
                        "Не удалось отправить ответ после всех попыток",
                        response=response,
                    )
                    return False
        
        return False
    
    async def _wait_before_retry(self, delay: float = 1.0) -> None:
        """
        Ожидание перед повторной попыткой
        
        Args:
            delay: Задержка в секундах
        """
        import asyncio
        await asyncio.sleep(delay)
    
    def create_response(
        self,
        command_reply: str,
        id_request: str,
        reply: str = "пусто",
        additional_data: Optional[dict] = None,
    ) -> dict:
        """
        Создание структуры ответа
        
        Args:
            command_reply: Команда, на которую отвечаем
            id_request: ID запроса
            reply: Результат обработки
            additional_data: Дополнительные данные
        
        Returns:
            Структурированный ответ
        """
        response = {
            "command": "reply_from",
            "command_reply": command_reply,
            "id_request": id_request,
            "payload": {
                "reply": reply,
                "additional_data": additional_data or "пусто",
            }
        }
        
        return response
