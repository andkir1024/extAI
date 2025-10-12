# extAI - RabbitMQ Integration Service

Сервис для обработки команд из RabbitMQ с поддержкой AI-анализа документов (вакансий и резюме).

## Описание

extAI - это асинхронное Python-приложение, которое:
- Получает команды из RabbitMQ очередей
- Обрабатывает документы (PDF, DOCX)
- Отправляет результаты обратно в RabbitMQ
- Поддерживает Dead Letter Queue (DLQ) для обработки ошибок
- Ограничивает параллельную обработку (до 100 задач одновременно)

## Архитектура

```
extAI/
├── src/
│   ├── config.py              # Конфигурация из .env
│   ├── main.py                # Главное приложение
│   ├── rabbitmq/              # RabbitMQ интеграция
│   │   ├── connection.py      # Управление подключением
│   │   ├── consumer.py        # Получение сообщений
│   │   └── publisher.py       # Отправка ответов
│   ├── processors/            # Процессоры команд
│   │   ├── base.py            # Базовый класс
│   │   ├── vacancy_processor.py
│   │   ├── resume_processor.py
│   │   ├── ai_processor.py
│   │   └── registry.py        # Реестр процессоров
│   ├── document_handlers/     # Обработчики документов
│   │   ├── base.py
│   │   ├── pdf_handler.py
│   │   ├── docx_handler.py
│   │   └── factory.py         # Фабрика обработчиков
│   └── utils/
│       └── logger.py          # Логирование
├── tests/                     # Тесты
├── .env.example               # Пример конфигурации
├── requirements.txt           # Зависимости
├── Dockerfile                 # Docker образ
└── docker-compose.yml         # Docker Compose конфигурация
```

## Требования

- Python 3.11+
- RabbitMQ 3.x
- Docker и Docker Compose (для контейнеризации)

## Установка

### Локальная установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd extAI
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Скопируйте и настройте .env:
```bash
cp .env.example .env
# Отредактируйте .env под ваши настройки
```

### Docker установка

1. Скопируйте и настройте .env:
```bash
cp .env.example .env
```

2. Соберите и запустите контейнер:
```bash
docker-compose up -d --build
```

## Конфигурация

Все настройки задаются через переменные окружения в файле `.env`:

### RabbitMQ настройки
```env
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=admin123
RABBITMQ_VHOST=/
```

### Очереди
```env
QUEUE_VACANCY_AI=vacancy_ai_queue
QUEUE_RESUME_AI=resume_ai_queue
QUEUE_AI=ai_queue
QUEUE_REPLIES=replies_queue
```

### Dead Letter Queues
```env
QUEUE_VACANCY_DLQ=vacancy_ai_dlq
QUEUE_RESUME_DLQ=resume_ai_dlq
QUEUE_AI_DLQ=ai_dlq
```

### Производительность
```env
MAX_CONCURRENT_TASKS=100  # Максимум одновременных задач
PREFETCH_COUNT=10         # Количество предзагруженных сообщений
```

### Логирование
```env
LOG_LEVEL=INFO           # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT=json          # json или console
```

## Запуск

### Локальный запуск

```bash
# Активируйте виртуальное окружение
source venv/bin/activate

# Запустите приложение
python src/main.py
```

### Запуск в Docker

```bash
# Запуск
docker-compose up -d

# Просмотр логов
docker-compose logs -f extai

# Остановка
docker-compose down
```

### Запуск в VS Code

1. Откройте проект в VS Code
2. Нажмите F5 или выберите конфигурацию запуска:
   - **Python: Local Run** - локальный запуск с JSON логами
   - **Python: Local Run (Console Format)** - локальный запуск с читаемыми логами
   - **Docker: Build and Run** - запуск в Docker
   - **Docker: Attach to Container** - подключение к запущенному контейнеру

## Поддерживаемые команды

### 1. process_vacancy_ai
Обработка вакансии с документом.

**Входящее сообщение:**
```json
{
  "command": "process_vacancy_ai",
  "id_request": "1704123456789",
  "payload": {
    "name": "Название вакансии",
    "description": "Описание",
    "vacancy_binary": "base64_encoded_document",
    "size_bytes": 12345,
    "type_document": "pdf",
    "encoding": "base64"
  }
}
```

### 2. process_resume_ai
Обработка резюме с документом.

**Входящее сообщение:**
```json
{
  "command": "process_resume_ai",
  "id_request": "1704123456789",
  "payload": {
    "description": "Информация о кандидате",
    "resume_binary": "base64_encoded_document",
    "size_bytes": 12345,
    "type_document": "docx",
    "encoding": "base64"
  }
}
```

### 3. process_ai
Общая AI команда.

**Входящее сообщение:**
```json
{
  "command": "process_ai",
  "id_request": "1704123456789",
  "payload": {
    "description": "Текст для обработки"
  }
}
```

### Формат ответа

Все команды отправляют ответ в очередь `replies_queue`:

```json
{
  "command": "reply_from",
  "command_reply": "process_vacancy_ai",
  "id_request": "1704123456789",
  "payload": {
    "reply": "пусто",
    "additional_data": {
      "document_text": "Извлеченный текст...",
      "document_metadata": {...},
      "processed": true
    }
  }
}
```

## Поддерживаемые типы документов

- **PDF** (`type_document: "pdf"`)
- **DOCX/DOC** (`type_document: "docx"` или `"doc"`)

## Расширение функциональности

### Добавление нового типа документа

1. Создайте новый handler в `src/document_handlers/`:

```python
from .base import BaseDocumentHandler

class NewDocHandler(BaseDocumentHandler):
    def decode(self, binary_data: str, encoding: str = "base64") -> bytes:
        # Реализация декодирования
        pass
    
    def extract_text(self, binary_data: bytes) -> str:
        # Реализация извлечения текста
        pass
    
    def get_metadata(self, binary_data: bytes) -> dict:
        # Реализация получения метаданных
        pass
```

2. Зарегистрируйте handler в фабрике:

```python
from document_handlers.factory import DocumentHandlerFactory
from document_handlers.new_handler import NewDocHandler

DocumentHandlerFactory.register_handler("new_type", NewDocHandler)
```

### Добавление новой команды

1. Создайте новый processor в `src/processors/`:

```python
from .base import BaseProcessor

class NewProcessor(BaseProcessor):
    async def process(self, payload: dict, id_request: str) -> dict:
        # Реализация обработки
        return self._create_response(
            id_request=id_request,
            command="new_command",
            reply="результат",
            additional_data={...}
        )
```

2. Зарегистрируйте processor:

```python
from processors.registry import ProcessorRegistry
from processors.new_processor import NewProcessor

ProcessorRegistry.register("new_command", NewProcessor)
```

## Мониторинг и отладка

### Просмотр логов

**Локально:**
```bash
# Логи выводятся в stdout
python src/main.py
```

**Docker:**
```bash
docker-compose logs -f extai
```

### RabbitMQ Management

Доступ к веб-интерфейсу RabbitMQ:
- URL: http://localhost:15672
- Логин: admin
- Пароль: admin123

### Health Check

Приложение включает health check для Docker:
```bash
docker ps  # Проверьте статус контейнера
```

## Обработка ошибок

- Сообщения с ошибками автоматически отправляются в Dead Letter Queue (DLQ)
- DLQ очереди: `vacancy_ai_dlq`, `resume_ai_dlq`, `ai_dlq`
- Логи содержат подробную информацию об ошибках

## Производительность

- Максимум 100 одновременных задач (настраивается через `MAX_CONCURRENT_TASKS`)
- Prefetch count: 10 сообщений (настраивается через `PREFETCH_COUNT`)
- Асинхронная обработка с использованием asyncio
- Graceful shutdown при получении SIGTERM/SIGINT

## Разработка

### Запуск тестов

```bash
pytest tests/
```

### Форматирование кода

```bash
black src/
```

### Линтинг

```bash
flake8 src/
```

## Troubleshooting

### Проблема: Не удается подключиться к RabbitMQ

**Решение:**
- Проверьте, что RabbitMQ запущен
- Проверьте настройки в `.env`
- Убедитесь, что порты не заблокированы

### Проблема: Ошибки при обработке документов

**Решение:**
- Проверьте, что документ корректно закодирован в base64
- Убедитесь, что `type_document` соответствует реальному типу файла
- Проверьте логи для подробной информации

### Проблема: Сообщения попадают в DLQ

**Решение:**
- Проверьте логи приложения
- Убедитесь, что структура сообщения корректна
- Проверьте, что все обязательные поля присутствуют

## Лицензия

[Укажите лицензию]

## Контакты

[Укажите контактную информацию]
