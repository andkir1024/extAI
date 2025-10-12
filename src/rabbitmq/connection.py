"""
Управление подключением к RabbitMQ
"""

import asyncio
from typing import Optional
import aio_pika
from aio_pika import Connection, Channel, Exchange, Queue
from aio_pika.abc import AbstractRobustConnection
from structlog import get_logger

from ..config import Config


class RabbitMQConnection:
    """Менеджер подключения к RabbitMQ"""
    
    def __init__(self, config: Config):
        """
        Инициализация менеджера подключения
        
        Args:
            config: Конфигурация приложения
        """
        self.config = config
        self.logger = get_logger(__name__)
        self.connection: Optional[AbstractRobustConnection] = None
        self.channel: Optional[Channel] = None
        self.exchanges: dict[str, Exchange] = {}
        self.queues: dict[str, Queue] = {}
    
    async def connect(self) -> None:
        """Установка подключения к RabbitMQ"""
        try:
            self.logger.info(
                "Подключение к RabbitMQ",
                host=self.config.rabbitmq_host,
                port=self.config.rabbitmq_port,
            )
            
            self.connection = await aio_pika.connect_robust(
                self.config.rabbitmq_url,
                timeout=self.config.connection_timeout,
                heartbeat=self.config.heartbeat,
            )
            
            self.channel = await self.connection.channel()
            await self.channel.set_qos(prefetch_count=self.config.prefetch_count)
            
            self.logger.info("Успешное подключение к RabbitMQ")
            
            # Инициализация exchanges и queues
            await self._setup_infrastructure()
            
        except Exception as e:
            self.logger.error("Ошибка подключения к RabbitMQ", error=str(e))
            raise
    
    async def _setup_infrastructure(self) -> None:
        """Настройка exchanges, queues и bindings"""
        try:
            self.logger.info("Настройка инфраструктуры RabbitMQ")
            
            # Создание exchanges
            await self._declare_exchanges()
            
            # Создание queues с DLQ
            await self._declare_queues()
            
            # Создание bindings
            await self._setup_bindings()
            
            self.logger.info("Инфраструктура RabbitMQ настроена")
            
        except Exception as e:
            self.logger.error("Ошибка настройки инфраструктуры", error=str(e))
            raise
    
    async def _declare_exchanges(self) -> None:
        """Объявление exchanges"""
        # Main exchange
        self.exchanges["main"] = await self.channel.declare_exchange(
            self.config.exchange_main,
            aio_pika.ExchangeType.TOPIC,
            durable=True,
        )
        
        # Replies exchange
        self.exchanges["replies"] = await self.channel.declare_exchange(
            self.config.exchange_replies,
            aio_pika.ExchangeType.TOPIC,
            durable=True,
        )
        
        # DLQ exchange
        self.exchanges["dlq"] = await self.channel.declare_exchange(
            self.config.exchange_dlq,
            aio_pika.ExchangeType.TOPIC,
            durable=True,
        )
        
        self.logger.info("Exchanges объявлены", exchanges=list(self.exchanges.keys()))
    
    async def _declare_queues(self) -> None:
        """Объявление queues с DLQ"""
        # Vacancy queue с DLQ
        vacancy_config = self.config.get_queue_config("vacancy")
        self.queues["vacancy"] = await self.channel.declare_queue(
            vacancy_config["queue"],
            durable=True,
            arguments=vacancy_config["arguments"],
        )
        self.queues["vacancy_dlq"] = await self.channel.declare_queue(
            vacancy_config["dlq"],
            durable=True,
        )
        
        # Resume queue с DLQ
        resume_config = self.config.get_queue_config("resume")
        self.queues["resume"] = await self.channel.declare_queue(
            resume_config["queue"],
            durable=True,
            arguments=resume_config["arguments"],
        )
        self.queues["resume_dlq"] = await self.channel.declare_queue(
            resume_config["dlq"],
            durable=True,
        )
        
        # AI queue с DLQ
        ai_config = self.config.get_queue_config("ai")
        self.queues["ai"] = await self.channel.declare_queue(
            ai_config["queue"],
            durable=True,
            arguments=ai_config["arguments"],
        )
        self.queues["ai_dlq"] = await self.channel.declare_queue(
            ai_config["dlq"],
            durable=True,
        )
        
        # Replies queue
        self.queues["replies"] = await self.channel.declare_queue(
            self.config.queue_replies,
            durable=True,
        )
        
        self.logger.info("Queues объявлены", queues=list(self.queues.keys()))
    
    async def _setup_bindings(self) -> None:
        """Настройка bindings между exchanges и queues"""
        # Bind vacancy queue
        await self.queues["vacancy"].bind(
            self.exchanges["main"],
            routing_key=self.config.routing_key_vacancy,
        )
        
        # Bind resume queue
        await self.queues["resume"].bind(
            self.exchanges["main"],
            routing_key=self.config.routing_key_resume,
        )
        
        # Bind ai queue
        await self.queues["ai"].bind(
            self.exchanges["main"],
            routing_key=self.config.routing_key_ai,
        )
        
        # Bind replies queue
        await self.queues["replies"].bind(
            self.exchanges["replies"],
            routing_key=self.config.routing_key_reply,
        )
        
        # Bind DLQ queues
        await self.queues["vacancy_dlq"].bind(
            self.exchanges["dlq"],
            routing_key=self.config.queue_vacancy_dlq,
        )
        await self.queues["resume_dlq"].bind(
            self.exchanges["dlq"],
            routing_key=self.config.queue_resume_dlq,
        )
        await self.queues["ai_dlq"].bind(
            self.exchanges["dlq"],
            routing_key=self.config.queue_ai_dlq,
        )
        
        self.logger.info("Bindings настроены")
    
    async def disconnect(self) -> None:
        """Закрытие подключения"""
        try:
            if self.channel and not self.channel.is_closed:
                await self.channel.close()
            
            if self.connection and not self.connection.is_closed:
                await self.connection.close()
            
            self.logger.info("Подключение к RabbitMQ закрыто")
            
        except Exception as e:
            self.logger.error("Ошибка при закрытии подключения", error=str(e))
    
    def is_connected(self) -> bool:
        """Проверка состояния подключения"""
        return (
            self.connection is not None
            and not self.connection.is_closed
            and self.channel is not None
            and not self.channel.is_closed
        )
    
    async def reconnect(self) -> None:
        """Переподключение к RabbitMQ"""
        self.logger.info("Попытка переподключения к RabbitMQ")
        await self.disconnect()
        await asyncio.sleep(self.config.reconnect_delay)
        await self.connect()
