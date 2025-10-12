"""
Конфигурация приложения
Загрузка и валидация настроек из переменных окружения
"""

from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Config(BaseSettings):
    """Конфигурация приложения"""
    
    # RabbitMQ Settings
    rabbitmq_host: str = Field(default="rabbitmq", alias="RABBITMQ_HOST")
    rabbitmq_port: int = Field(default=5672, alias="RABBITMQ_PORT")
    rabbitmq_user: str = Field(default="admin", alias="RABBITMQ_USER")
    rabbitmq_password: str = Field(default="admin123", alias="RABBITMQ_PASSWORD")
    rabbitmq_vhost: str = Field(default="/", alias="RABBITMQ_VHOST")
    
    # Queue Names
    queue_vacancy_ai: str = Field(default="vacancy_ai_queue", alias="QUEUE_VACANCY_AI")
    queue_resume_ai: str = Field(default="resume_ai_queue", alias="QUEUE_RESUME_AI")
    queue_ai: str = Field(default="ai_queue", alias="QUEUE_AI")
    queue_replies: str = Field(default="replies_queue", alias="QUEUE_REPLIES")
    
    # Dead Letter Queues
    queue_vacancy_dlq: str = Field(default="vacancy_ai_dlq", alias="QUEUE_VACANCY_DLQ")
    queue_resume_dlq: str = Field(default="resume_ai_dlq", alias="QUEUE_RESUME_DLQ")
    queue_ai_dlq: str = Field(default="ai_dlq", alias="QUEUE_AI_DLQ")
    
    # Exchange Names
    exchange_main: str = Field(default="main_exchange", alias="EXCHANGE_MAIN")
    exchange_replies: str = Field(default="replies_exchange", alias="EXCHANGE_REPLIES")
    exchange_dlq: str = Field(default="dlq_exchange", alias="EXCHANGE_DLQ")
    
    # Routing Keys
    routing_key_vacancy: str = Field(default="vacancy.process", alias="ROUTING_KEY_VACANCY")
    routing_key_resume: str = Field(default="resume.process", alias="ROUTING_KEY_RESUME")
    routing_key_ai: str = Field(default="ai.process", alias="ROUTING_KEY_AI")
    routing_key_reply: str = Field(default="reply.from", alias="ROUTING_KEY_REPLY")
    
    # Performance Settings
    max_concurrent_tasks: int = Field(default=100, alias="MAX_CONCURRENT_TASKS")
    prefetch_count: int = Field(default=10, alias="PREFETCH_COUNT")
    
    # Connection Settings
    connection_timeout: int = Field(default=10, alias="CONNECTION_TIMEOUT")
    heartbeat: int = Field(default=600, alias="HEARTBEAT")
    reconnect_delay: int = Field(default=5, alias="RECONNECT_DELAY")
    
    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Валидация уровня логирования"""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"LOG_LEVEL должен быть одним из: {', '.join(valid_levels)}")
        return v_upper
    
    @field_validator("log_format")
    @classmethod
    def validate_log_format(cls, v: str) -> str:
        """Валидация формата логирования"""
        valid_formats = ["json", "console"]
        v_lower = v.lower()
        if v_lower not in valid_formats:
            raise ValueError(f"LOG_FORMAT должен быть одним из: {', '.join(valid_formats)}")
        return v_lower
    
    @field_validator("max_concurrent_tasks")
    @classmethod
    def validate_max_concurrent_tasks(cls, v: int) -> int:
        """Валидация максимального количества задач"""
        if v < 1 or v > 1000:
            raise ValueError("MAX_CONCURRENT_TASKS должен быть между 1 и 1000")
        return v
    
    @field_validator("prefetch_count")
    @classmethod
    def validate_prefetch_count(cls, v: int) -> int:
        """Валидация prefetch count"""
        if v < 1 or v > 100:
            raise ValueError("PREFETCH_COUNT должен быть между 1 и 100")
        return v
    
    @property
    def rabbitmq_url(self) -> str:
        """Формирование URL для подключения к RabbitMQ"""
        return (
            f"amqp://{self.rabbitmq_user}:{self.rabbitmq_password}"
            f"@{self.rabbitmq_host}:{self.rabbitmq_port}{self.rabbitmq_vhost}"
        )
    
    def get_queue_config(self, queue_type: str) -> dict:
        """Получение конфигурации очереди с DLQ"""
        queue_map = {
            "vacancy": (self.queue_vacancy_ai, self.queue_vacancy_dlq),
            "resume": (self.queue_resume_ai, self.queue_resume_dlq),
            "ai": (self.queue_ai, self.queue_ai_dlq),
        }
        
        if queue_type not in queue_map:
            raise ValueError(f"Неизвестный тип очереди: {queue_type}")
        
        queue_name, dlq_name = queue_map[queue_type]
        
        return {
            "queue": queue_name,
            "dlq": dlq_name,
            "arguments": {
                "x-dead-letter-exchange": self.exchange_dlq,
                "x-dead-letter-routing-key": dlq_name,
            }
        }
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
