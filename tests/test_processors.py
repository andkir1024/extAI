"""
Тесты для процессоров команд
"""

import pytest
from src.processors.registry import ProcessorRegistry
from src.processors.vacancy_processor import VacancyProcessor
from src.processors.resume_processor import ResumeProcessor
from src.processors.ai_processor import AIProcessor


class TestProcessorRegistry:
    """Тесты для реестра процессоров"""
    
    def test_get_vacancy_processor(self):
        """Тест получения процессора вакансий"""
        processor = ProcessorRegistry.get_processor("process_vacancy_ai")
        assert isinstance(processor, VacancyProcessor)
    
    def test_get_resume_processor(self):
        """Тест получения процессора резюме"""
        processor = ProcessorRegistry.get_processor("process_resume_ai")
        assert isinstance(processor, ResumeProcessor)
    
    def test_get_ai_processor(self):
        """Тест получения AI процессора"""
        processor = ProcessorRegistry.get_processor("process_ai")
        assert isinstance(processor, AIProcessor)
    
    def test_unsupported_command(self):
        """Тест неподдерживаемой команды"""
        with pytest.raises(ValueError):
            ProcessorRegistry.get_processor("unknown_command")
    
    def test_is_supported(self):
        """Тест проверки поддержки команды"""
        assert ProcessorRegistry.is_supported("process_vacancy_ai") is True
        assert ProcessorRegistry.is_supported("process_resume_ai") is True
        assert ProcessorRegistry.is_supported("process_ai") is True
        assert ProcessorRegistry.is_supported("unknown") is False
    
    def test_get_supported_commands(self):
        """Тест получения списка поддерживаемых команд"""
        commands = ProcessorRegistry.get_supported_commands()
        assert "process_vacancy_ai" in commands
        assert "process_resume_ai" in commands
        assert "process_ai" in commands


@pytest.mark.asyncio
class TestVacancyProcessor:
    """Тесты для процессора вакансий"""
    
    async def test_process_invalid_payload(self):
        """Тест обработки невалидного payload"""
        processor = VacancyProcessor()
        payload = {"invalid": "data"}
        result = await processor.process(payload, "test_id")
        
        assert result is not None
        assert result["command"] == "reply_from"
        assert result["command_reply"] == "process_vacancy_ai"
        assert "Ошибка" in result["payload"]["reply"]


@pytest.mark.asyncio
class TestResumeProcessor:
    """Тесты для процессора резюме"""
    
    async def test_process_invalid_payload(self):
        """Тест обработки невалидного payload"""
        processor = ResumeProcessor()
        payload = {"invalid": "data"}
        result = await processor.process(payload, "test_id")
        
        assert result is not None
        assert result["command"] == "reply_from"
        assert result["command_reply"] == "process_resume_ai"
        assert "Ошибка" in result["payload"]["reply"]


@pytest.mark.asyncio
class TestAIProcessor:
    """Тесты для AI процессора"""
    
    async def test_process_valid_payload(self):
        """Тест обработки валидного payload"""
        processor = AIProcessor()
        payload = {"description": "Test description"}
        result = await processor.process(payload, "test_id")
        
        assert result is not None
        assert result["command"] == "reply_from"
        assert result["command_reply"] == "process_ai"
        assert result["id_request"] == "test_id"
        assert result["payload"]["additional_data"]["description"] == "Test description"
    
    async def test_process_invalid_payload(self):
        """Тест обработки невалидного payload"""
        processor = AIProcessor()
        payload = {"invalid": "data"}
        result = await processor.process(payload, "test_id")
        
        assert result is not None
        assert result["command"] == "reply_from"
        assert result["command_reply"] == "process_ai"
        assert "Ошибка" in result["payload"]["reply"]
