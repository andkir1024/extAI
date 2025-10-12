"""
Процессоры команд
"""

from .base import BaseProcessor
from .vacancy_processor import VacancyProcessor
from .resume_processor import ResumeProcessor
from .ai_processor import AIProcessor
from .registry import ProcessorRegistry

__all__ = [
    "BaseProcessor",
    "VacancyProcessor",
    "ResumeProcessor",
    "AIProcessor",
    "ProcessorRegistry",
]
