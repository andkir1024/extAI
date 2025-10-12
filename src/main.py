"""
Главное приложение extAI
Обработка команд из RabbitMQ
"""

import asyncio
import signal
import sys
from typing import Optional

from config import Config
from utils.logger import setup_logger
from rabbitmq import RabbitMQConnection, AsyncConsumer, AsyncPublisher
from processors.registry import ProcessorRegistry


class ExtAIApplication:
    """Главное приложение extAI"""
    
    def __init__(self):
        """Инициализация приложения"""
        # Загрузка конфигурации
        self.config = Config()
        
        # Настройка логирования
        self.logger = setup_logger(
            log_level=self.config.log_level,
            log_format=self.config.log_format,
        )
        
        # Компоненты RabbitMQ
        self.connection: Optional[RabbitMQConnection] = None
        self.consumer: Optional[AsyncConsumer] = None
        self.publisher: Optional[AsyncPublisher] = None
        
        # Семафор для ограничения параллельных задач
        self.semaphore = asyncio.Semaphore(self.config.max_concurrent_tasks)
        
        # Флаг для graceful shutdown
        self.shutdown_event = asyncio.Event()
        
        self.logger.info(
            "Приложение extAI инициализировано",
            max_concurrent_tasks=self.config.max_concurrent_tasks,
            log_level=self.config.log_level,
        )
    
    async def start(self) -> None:
        """Запуск приложения"""
        try:
            self.logger.info("Запуск приложения extAI")
            
            # Установка обработчиков сигналов
            self._setup_signal_handlers()
            
            # Подключение к RabbitMQ
            await self._connect_rabbitmq()
            
            # Запуск consumer
            await self._start_consumer()
            
            self.logger.info("Приложение extAI успешно запущено")
            
            # Ожидание сигнала завершения
            await self.shutdown_event.wait()
            
        except Exception as e:
            self.logger.error("Критическая ошибка при запуске", error=str(e))
            raise
        finally:
            await self.shutdown()
    
    async def _connect_rabbitmq(self) -> None:
        """Подключение к RabbitMQ"""
        self.logger.info("Подключение к RabbitMQ")
        
        self.connection = RabbitMQConnection(self.config)
        await self.connection.connect()
        
        self.consumer = AsyncConsumer(self.connection)
        self.publisher = AsyncPublisher(self.connection)
        
        self.logger.info("Подключение к RabbitMQ установлено")
    
    async def _start_consumer(self) -> None:
        """Запуск consumer"""
        self.logger.info("Запуск consumer")
        
        # Установка обработчика сообщений
        self.consumer.set_message_handler(self._handle_message)
        
        # Запуск прослушивания очередей
        await self.consumer.start_consuming()
        
        self.logger.info("Consumer запущен")
    
    async def _handle_message(self, message: dict) -> dict:
        """
        Обработка входящего сообщения
        
        Args:
            message: Данные сообщения
        
        Returns:
            Результат обработки
        """
        command = message.get("command")
        id_request = message.get("id_request")
        payload = message.get("payload", {})
        
        # Создание задачи с ограничением параллелизма
        async with self.semaphore:
            try:
                self.logger.info(
                    "Обработка сообщения",
                    command=command,
                    id_request=id_request,
                )
                
                # Проверка поддержки команды
                if not ProcessorRegistry.is_supported(command):
                    self.logger.error(
                        "Неподдерживаемая команда",
                        command=command,
                        supported=ProcessorRegistry.get_supported_commands(),
                    )
                    return None
                
                # Получение процессора
                processor = ProcessorRegistry.get_processor(command)
                
                # Обработка команды
                response = await processor.process(payload, id_request)
                
                # Отправка ответа
                if response:
                    success = await self.publisher.publish_reply(response)
                    if success:
                        self.logger.info(
                            "Сообщение успешно обработано и ответ отправлен",
                            command=command,
                            id_request=id_request,
                        )
                        return response
                    else:
                        self.logger.error(
                            "Не удалось отправить ответ",
                            command=command,
                            id_request=id_request,
                        )
                        return None
                else:
                    self.logger.warning(
                        "Процессор вернул пустой ответ",
                        command=command,
                        id_request=id_request,
                    )
                    return None
                
            except Exception as e:
                self.logger.error(
                    "Ошибка обработки сообщения",
                    command=command,
                    id_request=id_request,
                    error=str(e),
                    error_type=type(e).__name__,
                )
                return None
    
    def _setup_signal_handlers(self) -> None:
        """Установка обработчиков сигналов для graceful shutdown"""
        def signal_handler(sig, frame):
            self.logger.info(
                "Получен сигнал завершения",
                signal=signal.Signals(sig).name,
            )
            self.shutdown_event.set()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        self.logger.info("Обработчики сигналов установлены")
    
    async def shutdown(self) -> None:
        """Graceful shutdown приложения"""
        self.logger.info("Начало graceful shutdown")
        
        try:
            # Остановка consumer
            if self.consumer:
                await self.consumer.stop_consuming()
            
            # Закрытие подключения к RabbitMQ
            if self.connection:
                await self.connection.disconnect()
            
            self.logger.info("Приложение extAI остановлено")
            
        except Exception as e:
            self.logger.error("Ошибка при shutdown", error=str(e))


async def main():
    """Точка входа в приложение"""
    app = ExtAIApplication()
    await app.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nПриложение остановлено пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        sys.exit(1)
