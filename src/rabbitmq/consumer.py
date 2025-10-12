"""
Асинхронный consumer для получения сообщений из RabbitMQ
"""

import json
from typing import Callable, Awaitable
from aio_pika import IncomingMessage
from structlog import get_logger

from .connection import RabbitMQConnection


class AsyncConsumer:
    """Асинхронный consumer для RabbitMQ"""
    
    def __init__(self, connection: RabbitMQConnection):
        """
        Инициализация consumer
        
        Args:
            connection: Менеджер подключения к RabbitMQ
        """
        self.connection = connection
        self.logger = get_logger(__name__)
        self.message_handler: Callable[[dict], Awaitable[dict]] = None
    
    def set_message_handler(self, handler: Callable[[dict], Awaitable[dict]]) -> None:
        """
        Установка обработчика сообщений
        
        Args:
            handler: Асинхронная функция для обработки сообщений
        """
        self.message_handler = handler
    
    async def start_consuming(self) -> None:
        """Запуск прослушивания очередей"""
        if not self.message_handler:
            raise ValueError("Message handler не установлен")
        
        self.logger.info("Запуск consumer для всех очередей")
        
        # Подписка на vacancy queue
        await self.connection.queues["vacancy"].consume(
            self._process_message,
            no_ack=False,
        )
        
        # Подписка на resume queue
        await self.connection.queues["resume"].consume(
            self._process_message,
            no_ack=False,
        )
        
        # Подписка на ai queue
        await self.connection.queues["ai"].consume(
            self._process_message,
            no_ack=False,
        )
        
        self.logger.info("Consumer запущен и слушает очереди")
    
    async def _process_message(self, message: IncomingMessage) -> None:
        """
        Обработка входящего сообщения
        
        Args:
            message: Входящее сообщение из RabbitMQ
        """
        async with message.process(ignore_processed=True):
            try:
                # Декодирование сообщения
                body = message.body.decode()
                data = json.loads(body)
                
                self.logger.info(
                    "Получено сообщение",
                    command=data.get("command"),
                    id_request=data.get("id_request"),
                    queue=message.routing_key,
                )
                
                # Валидация структуры сообщения
                if not self._validate_message(data):
                    self.logger.error(
                        "Невалидная структура сообщения",
                        data=data,
                    )
                    await message.nack(requeue=False)
                    return
                
                # Обработка сообщения через handler
                response = await self.message_handler(data)
                
                if response:
                    self.logger.info(
                        "Сообщение успешно обработано",
                        command=data.get("command"),
                        id_request=data.get("id_request"),
                    )
                    await message.ack()
                else:
                    self.logger.warning(
                        "Обработка сообщения вернула пустой результат",
                        command=data.get("command"),
                        id_request=data.get("id_request"),
                    )
                    await message.nack(requeue=False)
                
            except json.JSONDecodeError as e:
                self.logger.error(
                    "Ошибка декодирования JSON",
                    error=str(e),
                    body=message.body.decode() if message.body else None,
                )
                await message.nack(requeue=False)
                
            except Exception as e:
                self.logger.error(
                    "Ошибка обработки сообщения",
                    error=str(e),
                    error_type=type(e).__name__,
                )
                # Отправка в DLQ
                await message.nack(requeue=False)
    
    def _validate_message(self, data: dict) -> bool:
        """
        Валидация структуры сообщения
        
        Args:
            data: Данные сообщения
        
        Returns:
            True если сообщение валидно
        """
        required_fields = ["command", "id_request", "payload"]
        
        # Проверка наличия обязательных полей
        if not all(field in data for field in required_fields):
            self.logger.error(
                "Отсутствуют обязательные поля",
                required=required_fields,
                present=list(data.keys()),
            )
            return False
        
        # Проверка типов
        if not isinstance(data["command"], str):
            self.logger.error("Поле 'command' должно быть строкой")
            return False
        
        if not isinstance(data["id_request"], str):
            self.logger.error("Поле 'id_request' должно быть строкой")
            return False
        
        if not isinstance(data["payload"], dict):
            self.logger.error("Поле 'payload' должно быть объектом")
            return False
        
        return True
    
    async def stop_consuming(self) -> None:
        """Остановка прослушивания очередей"""
        self.logger.info("Остановка consumer")
        # Consumer автоматически остановится при закрытии канала
