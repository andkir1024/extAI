# Быстрый старт extAI

## Минимальная настройка для запуска

### 1. Подготовка окружения

```bash
# Клонирование репозитория
cd extAI

# Создание .env файла
cp .env.example .env
```

### 2. Настройка .env

Отредактируйте `.env` и укажите параметры вашего RabbitMQ:

```env
RABBITMQ_HOST=localhost  # или IP адрес вашего RabbitMQ сервера
RABBITMQ_PORT=5672
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=admin123
```

### 3. Запуск

#### Вариант A: Локальный запуск

```bash
# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или venv\Scripts\activate для Windows

# Установка зависимостей
pip install -r requirements.txt

# Запуск
python src/main.py
```

#### Вариант B: Docker запуск

```bash
# Сборка и запуск
docker-compose up -d --build

# Просмотр логов
docker-compose logs -f extai
```

### 4. Проверка работы

Отправьте тестовое сообщение в RabbitMQ:

```python
import pika
import json
import base64

# Подключение к RabbitMQ
connection = pika.BlockingConnection(
    pika.ConnectionParameters('localhost')
)
channel = connection.channel()

# Тестовое сообщение
message = {
    "command": "process_ai",
    "id_request": "test_123",
    "payload": {
        "description": "Тестовое сообщение"
    }
}

# Отправка
channel.basic_publish(
    exchange='main_exchange',
    routing_key='ai.process',
    body=json.dumps(message)
)

print("Сообщение отправлено!")
connection.close()
```

### 5. Проверка ответа

Ответ придет в очередь `replies_queue`. Проверьте его через RabbitMQ Management UI:
- URL: http://localhost:15672
- Логин: admin
- Пароль: admin123

## Структура сообщений

### Обработка вакансии

```json
{
  "command": "process_vacancy_ai",
  "id_request": "unique_id",
  "payload": {
    "name": "Python Developer",
    "description": "Описание вакансии",
    "vacancy_binary": "base64_encoded_pdf_or_docx",
    "type_document": "pdf",
    "encoding": "base64"
  }
}
```

### Обработка резюме

```json
{
  "command": "process_resume_ai",
  "id_request": "unique_id",
  "payload": {
    "description": "Информация о кандидате",
    "resume_binary": "base64_encoded_pdf_or_docx",
    "type_document": "docx",
    "encoding": "base64"
  }
}
```

### Общая AI команда

```json
{
  "command": "process_ai",
  "id_request": "unique_id",
  "payload": {
    "description": "Любой текст для обработки"
  }
}
```

## Troubleshooting

### Ошибка подключения к RabbitMQ

```bash
# Проверьте, что RabbitMQ запущен
docker ps | grep rabbitmq

# Проверьте логи
docker-compose logs extai
```

### Сообщения не обрабатываются

1. Проверьте формат сообщения (должен быть JSON)
2. Убедитесь, что все обязательные поля присутствуют
3. Проверьте routing key соответствует настройкам

### Просмотр логов

```bash
# Docker
docker-compose logs -f extai

# Локально
# Логи выводятся в консоль
```

## Дополнительная информация

Полная документация: [README.md](README.md)
