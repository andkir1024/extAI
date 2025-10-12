# AI Development Guide - extAI Project

## Статус проекта

**Версия:** 1.0.0  
**Дата:** 10.12.2025  
**Статус:** ✅ Базовая реализация завершена

---

## Обзор проекта

extAI - это асинхронный Python-сервис для обработки команд из RabbitMQ с поддержкой анализа документов (вакансий и резюме). Проект реализован с использованием современных практик разработки и готов к дальнейшему расширению AI-функциональностью.

---

## Текущая архитектура

### Компоненты системы

```
extAI/
├── src/
│   ├── config.py                    # ✅ Конфигурация (Pydantic)
│   ├── main.py                      # ✅ Главное приложение
│   ├── rabbitmq/                    # ✅ RabbitMQ интеграция
│   │   ├── connection.py            # Управление подключением + DLQ
│   │   ├── consumer.py              # Асинхронный consumer
│   │   └── publisher.py             # Publisher для ответов
│   ├── processors/                  # ✅ Процессоры команд
│   │   ├── base.py                  # Базовый класс (паттерн Strategy)
│   │   ├── vacancy_processor.py     # Обработка вакансий
│   │   ├── resume_processor.py      # Обработка резюме
│   │   ├── ai_processor.py          # Общие AI команды
│   │   └── registry.py              # Реестр процессоров
│   ├── document_handlers/           # ✅ Обработчики документов
│   │   ├── base.py                  # Базовый класс
│   │   ├── pdf_handler.py           # PDF обработка (PyPDF2)
│   │   ├── docx_handler.py          # DOCX обработка (python-docx)
│   │   └── factory.py               # Фабрика (паттерн Factory)
│   └── utils/
│       └── logger.py                # ✅ Структурированное логирование
├── tests/                           # ✅ Unit тесты
├── .env.example                     # ✅ Шаблон конфигурации
├── requirements.txt                 # ✅ Зависимости
├── Dockerfile                       # ✅ Multi-stage build
├── docker-compose.yml               # ✅ Docker Compose
└── .vscode/launch.json              # ✅ VS Code конфигурации
```

### Технологический стек

**Основные библиотеки:**
- `aio-pika==9.4.0` - асинхронный RabbitMQ клиент
- `pydantic==2.5.0` - валидация конфигурации
- `structlog==24.1.0` - структурированное логирование
- `PyPDF2==3.0.1` - обработка PDF
- `python-docx==1.1.0` - обработка DOCX

**Python:** 3.11+

---

## Реализованная функциональность

### ✅ Завершено

1. **RabbitMQ интеграция**
   - Асинхронное подключение с автопереподключением
   - Поддержка Dead Letter Queue (DLQ)
   - Prefetch control для управления нагрузкой
   - Graceful shutdown

2. **Обработка документов**
   - PDF: извлечение текста и метаданных
   - DOCX/DOC: извлечение текста, таблиц и метаданных
   - Base64 декодирование
   - Расширяемая архитектура (Factory pattern)

3. **Процессоры команд**
   - `process_vacancy_ai` - обработка вакансий
   - `process_resume_ai` - обработка резюме
   - `process_ai` - общие команды
   - Расширяемая архитектура (Strategy pattern + Registry)

4. **Производительность**
   - Асинхронная обработка (asyncio)
   - Ограничение параллельных задач (Semaphore, до 100)
   - Неблокирующая обработка сообщений

5. **Инфраструктура**
   - Docker контейнеризация
   - VS Code debug конфигурации
   - Структурированное логирование (JSON/Console)
   - Валидация конфигурации

6. **Документация**
   - README.md - полная документация
   - QUICKSTART.md - быстрый старт
   - Комментарии в коде
   - Примеры использования

### ⏳ Заглушки (требуют AI-реализации)

В текущей версии все процессоры возвращают заглушки:

```python
# В ответах:
"reply": "пусто"
"additional_data": "пусто"  # или базовая информация о документе
```

**Что нужно добавить:**
- Реальный AI-анализ документов
- Извлечение ключевой информации
- Генерация осмысленных ответов

---

## Точки расширения для AI

### 1. Интеграция LLM API

**Файлы для модификации:**
- `src/processors/vacancy_processor.py`
- `src/processors/resume_processor.py`
- `src/processors/ai_processor.py`

**Рекомендуемые библиотеки:**
```python
# OpenAI
openai==1.3.0

# Anthropic Claude
anthropic==0.7.0

# Local LLM
langchain==0.1.0
llama-cpp-python==0.2.0

# Embeddings
sentence-transformers==2.2.0
```

**Пример интеграции в vacancy_processor.py:**

```python
async def process(self, payload: dict, id_request: str) -> dict:
    # ... существующий код обработки документа ...
    
    # Новый код для AI-анализа:
    if doc_result.get("success"):
        text = doc_result.get("text", "")
        
        # Вызов LLM API
        ai_analysis = await self._analyze_with_llm(text, payload)
        
        additional_data = {
            "name": name,
            "description": description,
            "document_text": text,
            "document_metadata": doc_result.get("metadata", {}),
            "ai_analysis": ai_analysis,  # Новое поле
            "processed": True,
        }
        
        return self._create_response(
            id_request=id_request,
            command="process_vacancy_ai",
            reply=ai_analysis.get("summary", "пусто"),
            additional_data=additional_data,
        )

async def _analyze_with_llm(self, text: str, payload: dict) -> dict:
    """AI-анализ вакансии"""
    # Реализация вызова LLM
    pass
```

### 2. Добавление AI-сервиса

**Создать новый модуль:** `src/ai/`

```
src/ai/
├── __init__.py
├── llm_client.py          # Клиент для LLM API
├── prompts.py             # Промпты для разных задач
├── embeddings.py          # Работа с эмбеддингами
└── analyzers/
    ├── vacancy_analyzer.py
    ├── resume_analyzer.py
    └── text_analyzer.py
```

**Пример структуры llm_client.py:**

```python
from typing import Optional
import openai
from structlog import get_logger

class LLMClient:
    """Клиент для работы с LLM API"""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model
        self.logger = get_logger(__name__)
        openai.api_key = api_key
    
    async def analyze_text(
        self,
        text: str,
        prompt_template: str,
        **kwargs
    ) -> dict:
        """Анализ текста через LLM"""
        try:
            prompt = prompt_template.format(text=text, **kwargs)
            
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Вы - эксперт по анализу документов."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
            )
            
            return {
                "success": True,
                "result": response.choices[0].message.content,
                "tokens_used": response.usage.total_tokens,
            }
            
        except Exception as e:
            self.logger.error("Ошибка LLM анализа", error=str(e))
            return {
                "success": False,
                "error": str(e),
            }
```

### 3. Промпты для анализа

**Создать:** `src/ai/prompts.py`

```python
VACANCY_ANALYSIS_PROMPT = """
Проанализируй следующую вакансию и извлеки ключевую информацию:

{text}

Верни результат в формате JSON:
{{
    "position": "название позиции",
    "company": "название компании",
    "requirements": ["требование 1", "требование 2", ...],
    "responsibilities": ["обязанность 1", "обязанность 2", ...],
    "skills": ["навык 1", "навык 2", ...],
    "experience_years": число лет опыта,
    "salary_range": "диапазон зарплаты",
    "location": "местоположение",
    "employment_type": "тип занятости",
    "summary": "краткое резюме вакансии"
}}
"""

RESUME_ANALYSIS_PROMPT = """
Проанализируй следующее резюме и извлеки ключевую информацию:

{text}

Верни результат в формате JSON:
{{
    "name": "ФИО кандидата",
    "position": "желаемая позиция",
    "experience_years": число лет опыта,
    "skills": ["навык 1", "навык 2", ...],
    "education": ["образование 1", "образование 2", ...],
    "work_history": [
        {{"company": "компания", "position": "должность", "duration": "период"}}
    ],
    "languages": ["язык 1", "язык 2", ...],
    "summary": "краткое резюме кандидата"
}}
"""

MATCHING_PROMPT = """
Оцени соответствие кандидата вакансии:

Вакансия:
{vacancy_text}

Резюме:
{resume_text}

Верни результат в формате JSON:
{{
    "match_score": число от 0 до 100,
    "matching_skills": ["совпадающий навык 1", ...],
    "missing_skills": ["недостающий навык 1", ...],
    "strengths": ["сильная сторона 1", ...],
    "concerns": ["проблема 1", ...],
    "recommendation": "рекомендация по найму"
}}
"""
```

### 4. Обновление конфигурации

**Добавить в `.env.example` и `src/config.py`:**

```env
# AI Settings
AI_PROVIDER=openai  # openai, anthropic, local
AI_API_KEY=your_api_key_here
AI_MODEL=gpt-4
AI_TEMPERATURE=0.7
AI_MAX_TOKENS=2000

# Embeddings (опционально)
EMBEDDINGS_MODEL=text-embedding-ada-002
VECTOR_DB_URL=http://localhost:6333  # Qdrant или другая векторная БД
```

**В config.py:**

```python
class Config(BaseSettings):
    # ... существующие поля ...
    
    # AI Settings
    ai_provider: str = Field(default="openai", alias="AI_PROVIDER")
    ai_api_key: Optional[str] = Field(default=None, alias="AI_API_KEY")
    ai_model: str = Field(default="gpt-4", alias="AI_MODEL")
    ai_temperature: float = Field(default=0.7, alias="AI_TEMPERATURE")
    ai_max_tokens: int = Field(default=2000, alias="AI_MAX_TOKENS")
```

### 5. Добавление кэширования

**Для оптимизации затрат на LLM:**

```python
# src/ai/cache.py
import hashlib
import json
from typing import Optional
import redis

class AICache:
    """Кэш для результатов AI-анализа"""
    
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)
        self.ttl = 86400  # 24 часа
    
    def _make_key(self, text: str, prompt: str) -> str:
        """Создание ключа кэша"""
        content = f"{text}:{prompt}"
        return f"ai_cache:{hashlib.sha256(content.encode()).hexdigest()}"
    
    async def get(self, text: str, prompt: str) -> Optional[dict]:
        """Получение из кэша"""
        key = self._make_key(text, prompt)
        cached = self.redis.get(key)
        if cached:
            return json.loads(cached)
        return None
    
    async def set(self, text: str, prompt: str, result: dict):
        """Сохранение в кэш"""
        key = self._make_key(text, prompt)
        self.redis.setex(key, self.ttl, json.dumps(result))
```

---

## Рекомендации по развитию

### Фаза 1: Базовая AI-интеграция (1-2 недели)

1. **Добавить LLM клиент**
   - Выбрать провайдера (OpenAI, Anthropic, локальный)
   - Реализовать `src/ai/llm_client.py`
   - Добавить обработку ошибок и retry логику

2. **Создать промпты**
   - Разработать промпты для анализа вакансий
   - Разработать промпты для анализа резюме
   - Протестировать качество ответов

3. **Интегрировать в процессоры**
   - Обновить `vacancy_processor.py`
   - Обновить `resume_processor.py`
   - Обновить `ai_processor.py`

4. **Тестирование**
   - Unit тесты с mock LLM
   - Интеграционные тесты с реальным API
   - Нагрузочное тестирование

### Фаза 2: Расширенная функциональность (2-3 недели)

1. **Векторный поиск**
   - Интеграция векторной БД (Qdrant, Pinecone)
   - Создание эмбеддингов для документов
   - Семантический поиск похожих вакансий/резюме

2. **Matching система**
   - Сопоставление резюме и вакансий
   - Scoring система
   - Рекомендации по улучшению

3. **Кэширование**
   - Redis для кэширования результатов
   - Оптимизация затрат на API

4. **Мониторинг**
   - Метрики использования AI
   - Отслеживание затрат
   - Quality metrics

### Фаза 3: Продвинутые возможности (3-4 недели)

1. **Multi-modal анализ**
   - Обработка изображений в документах
   - Анализ форматирования

2. **Персонализация**
   - Fine-tuning моделей
   - Адаптация под специфику компании

3. **Аналитика**
   - Агрегация данных по вакансиям
   - Тренды рынка труда
   - Рекомендации по зарплатам

---

## Структура данных для AI-ответов

### Формат ответа для вакансии

```json
{
  "command": "reply_from",
  "command_reply": "process_vacancy_ai",
  "id_request": "1704123456789",
  "payload": {
    "reply": "Краткое резюме вакансии",
    "additional_data": {
      "document_text": "Полный текст документа",
      "document_metadata": {
        "pages": 2,
        "size_bytes": 12345,
        "type": "pdf"
      },
      "ai_analysis": {
        "position": "Senior Python Developer",
        "company": "Tech Corp",
        "requirements": [
          "Python 3.9+",
          "FastAPI/Django",
          "PostgreSQL",
          "Docker"
        ],
        "responsibilities": [
          "Разработка backend сервисов",
          "Code review",
          "Менторинг junior разработчиков"
        ],
        "skills": [
          "Python",
          "FastAPI",
          "PostgreSQL",
          "Docker",
          "Git"
        ],
        "experience_years": 5,
        "salary_range": "200000-300000 RUB",
        "location": "Москва (гибрид)",
        "employment_type": "Полная занятость",
        "summary": "Требуется опытный Python разработчик..."
      },
      "processed": true,
      "ai_provider": "openai",
      "ai_model": "gpt-4",
      "tokens_used": 1500
    }
  }
}
```

### Формат ответа для резюме

```json
{
  "command": "reply_from",
  "command_reply": "process_resume_ai",
  "id_request": "1704123456789",
  "payload": {
    "reply": "Краткое резюме кандидата",
    "additional_data": {
      "document_text": "Полный текст резюме",
      "document_metadata": {...},
      "ai_analysis": {
        "name": "Иван Иванов",
        "position": "Python Developer",
        "experience_years": 5,
        "skills": [
          "Python",
          "Django",
          "PostgreSQL",
          "Docker"
        ],
        "education": [
          "МГУ, Прикладная математика, 2018"
        ],
        "work_history": [
          {
            "company": "Tech Corp",
            "position": "Python Developer",
            "duration": "2020-2023"
          }
        ],
        "languages": ["Русский (родной)", "Английский (B2)"],
        "summary": "Опытный Python разработчик с 5 годами опыта..."
      },
      "processed": true
    }
  }
}
```

---

## Метрики и мониторинг

### Рекомендуемые метрики для отслеживания

1. **Производительность**
   - Время обработки документа
   - Время AI-анализа
   - Throughput (сообщений/сек)

2. **Качество**
   - Успешность извлечения текста
   - Точность AI-анализа (требует валидации)
   - Количество ошибок

3. **Затраты**
   - Использованные токены
   - Стоимость API вызовов
   - Cache hit rate

4. **Бизнес-метрики**
   - Количество обработанных вакансий
   - Количество обработанных резюме
   - Matching score distribution

### Инструменты мониторинга

```python
# Добавить в requirements.txt
prometheus-client==0.19.0
grafana-client==3.5.0
```

---

## Безопасность и best practices

### 1. API ключи
- Хранить в переменных окружения
- Использовать secrets management (Vault, AWS Secrets Manager)
- Ротация ключей

### 2. Rate limiting
```python
from aiolimiter import AsyncLimiter

class LLMClient:
    def __init__(self):
        # 60 запросов в минуту
        self.rate_limiter = AsyncLimiter(60, 60)
    
    async def analyze_text(self, text: str):
        async with self.rate_limiter:
            # API вызов
            pass
```

### 3. Обработка чувствительных данных
- Не логировать персональные данные
- Маскировать чувствительную информацию
- GDPR compliance

### 4. Валидация AI-ответов
```python
from pydantic import BaseModel

class VacancyAnalysis(BaseModel):
    position: str
    company: str
    requirements: list[str]
    # ... другие поля
    
    @validator('experience_years')
    def validate_experience(cls, v):
        if v < 0 or v > 50:
            raise ValueError('Invalid experience years')
        return v
```

---

## Тестирование AI-компонентов

### Mock для LLM

```python
# tests/mocks/llm_mock.py
class MockLLMClient:
    """Mock для тестирования без реальных API вызовов"""
    
    async def analyze_text(self, text: str, prompt: str):
        return {
            "success": True,
            "result": {
                "position": "Test Position",
                "company": "Test Company",
                "skills": ["Python", "Docker"],
                "summary": "Test summary"
            },
            "tokens_used": 100
        }
```

### Интеграционные тесты

```python
# tests/integration/test_ai_integration.py
@pytest.mark.integration
@pytest.mark.asyncio
async def test_vacancy_analysis_with_real_llm():
    """Тест с реальным LLM API (требует API ключ)"""
    if not os.getenv("AI_API_KEY"):
        pytest.skip("AI_API_KEY not set")
    
    processor = VacancyProcessor()
    # ... тест
```

---

## Контрольный список для AI-интеграции

### Подготовка
- [ ] Выбрать AI провайдера (OpenAI/Anthropic/Local)
- [ ] Получить API ключи
- [ ] Определить бюджет на API вызовы
- [ ] Изучить rate limits провайдера

### Разработка
- [ ] Создать модуль `src/ai/`
- [ ] Реализовать LLM клиент
- [ ] Разработать промпты
- [ ] Добавить валидацию ответов
- [ ] Интегрировать в процессоры
- [ ] Добавить обработку ошибок
- [ ] Реализовать retry логику

### Оптимизация
- [ ] Добавить кэширование
- [ ] Настроить rate limiting
- [ ] Оптимизировать промпты (уменьшить токены)
- [ ] Добавить batch processing где возможно

### Мониторинг
- [ ] Добавить метрики
- [ ] Настроить логирование
- [ ] Создать дашборды
- [ ] Настроить алерты

### Тестирование
- [ ] Unit тесты с mocks
- [ ] Интеграционные тесты
- [ ] Нагрузочное тестирование
- [ ] Валидация качества ответов

### Документация
- [ ] Обновить README.md
- [ ] Документировать промпты
- [ ] Примеры использования
- [ ] API документация

---

## Полезные ресурсы

### Документация AI провайдеров
- [OpenAI API](https://platform.openai.com/docs)
- [Anthropic Claude](https://docs.anthropic.com)
- [LangChain](https://python.langchain.com/docs/get_started/introduction)

### Векторные БД
- [Qdrant](https://qdrant.tech/documentation/)
- [Pinecone](https://docs.pinecone.io/)
- [Weaviate](https://weaviate.io/developers/weaviate)

### Best Practices
- [OpenAI Best Practices](https://platform.openai.com/docs/guides/production-best-practices)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)

---

## Контакты для вопросов

При возникновении вопросов по развитию проекта:
1. Изучите текущую документацию (README.md, QUICKSTART.md)
2. Проверьте комментарии в коде
3. Обратитесь к этому руководству для понимания архитектуры

---

**Последнее обновление:** 10.12.2025  
**Автор:** AI Development Team  
**Версия документа:** 1.0
