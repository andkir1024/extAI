"""
Реестр процессоров команд
"""

from typing import Dict, Type
from structlog import get_logger

from .base import BaseProcessor
from .vacancy_processor import VacancyProcessor
from .resume_processor import ResumeProcessor
from .ai_processor import AIProcessor


class ProcessorRegistry:
    """Реестр для управления процессорами команд"""
    
    _processors: Dict[str, Type[BaseProcessor]] = {
        "process_vacancy_ai": VacancyProcessor,
        "process_resume_ai": ResumeProcessor,
        "process_ai": AIProcessor,
    }
    
    _logger = get_logger(__name__)
    
    @classmethod
    def register(cls, command: str, processor_class: Type[BaseProcessor]) -> None:
        """
        Регистрация нового процессора
        
        Args:
            command: Название команды
            processor_class: Класс процессора
        """
        cls._processors[command] = processor_class
        cls._logger.info(
            "Зарегистрирован новый процессор",
            command=command,
            processor=processor_class.__name__,
        )
    
    @classmethod
    def get_processor(cls, command: str) -> BaseProcessor:
        """
        Получение процессора по команде
        
        Args:
            command: Название команды
        
        Returns:
            Экземпляр процессора
        
        Raises:
            ValueError: Если процессор для команды не найден
        """
        if command not in cls._processors:
            cls._logger.error(
                "Процессор не найден",
                command=command,
                available_commands=list(cls._processors.keys()),
            )
            raise ValueError(
                f"Процессор для команды '{command}' не найден. "
                f"Доступные команды: {', '.join(cls._processors.keys())}"
            )
        
        processor_class = cls._processors[command]
        processor = processor_class()
        
        cls._logger.debug(
            "Создан процессор команды",
            command=command,
            processor=processor_class.__name__,
        )
        
        return processor
    
    @classmethod
    def get_supported_commands(cls) -> list:
        """
        Получение списка поддерживаемых команд
        
        Returns:
            Список поддерживаемых команд
        """
        return list(cls._processors.keys())
    
    @classmethod
    def is_supported(cls, command: str) -> bool:
        """
        Проверка поддержки команды
        
        Args:
            command: Название команды
        
        Returns:
            True если команда поддерживается
        """
        return command in cls._processors
