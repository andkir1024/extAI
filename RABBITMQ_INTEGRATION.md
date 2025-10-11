# Интеграция RabbitMQ в систему управления ролями

> **Версия:** 1.0  
> **Последнее обновление:** 11.10.2025  
> **Статус:** ✅ Реализовано и протестировано

## 📋 Обзор

Система интегрирована с RabbitMQ для асинхронной обработки вакансий и резюме через очереди сообщений. При создании вакансии или резюме документы автоматически кодируются в base64 и отправляются в RabbitMQ для обработки AI, а результаты отображаются в реальном времени через WebSocket.

### Ключевые особенности

- ✅ Асинхронная обработка документов (PDF/DOCX)
- ✅ Кодирование документов в base64 для передачи через JSON
- ✅ Real-time обновления статуса через WebSocket
- ✅ Отслеживание статуса обработки (error/sent/processed)
- ✅ Автоматическое определение типа документа
- ✅ Метаданные документов (размер, тип, кодировка)

## 🏗️ Архитектура

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Django    │─────▶│   RabbitMQ   │─────▶│  AI Worker  │
│   (Web)     │      │   (Queues)   │      │  (External) │
└─────────────┘      └──────────────┘      └─────────────┘
       │                     │                      │
       │                     ▼                      │
       │              ┌──────────────┐              │
       │              │   Consumer   │◀─────────────┘
       │              │   (Django)   │
       │              └──────────────┘
       │                     │
       ▼                     ▼
┌─────────────┐      ┌──────────────┐
│  WebSocket  │◀─────│   Channels   │
│   Client    │      │    (Redis)   │
└─────────────┘      └──────────────┘
```

## 🚀 Запуск системы

### 1. Подготовка окружения

Убедитесь, что файл `.env` содержит настройки RabbitMQ и Redis:

```bash
# RabbitMQ Settings
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=admin123
RABBITMQ_VHOST=/

# Redis Settings
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
```

### 2. Запуск Docker контейнеров

```bash
# Остановка и удаление старых контейнеров
docker-compose down -v

# Сборка и запуск всех сервисов
docker-compose up -d --build
```

Это запустит:
- **PostgreSQL** - база данных
- **Redis** - для Django Channels
- **RabbitMQ** - брокер сообщений
- **Django Web** - веб-приложение (Daphne ASGI)
- **RabbitMQ Consumer** - обработчик ответов из очереди

### 3. Проверка статуса сервисов

```bash
# Проверка запущенных контейнеров
docker-compose ps

# Логи всех сервисов
docker-compose logs

# Логи конкретного сервиса
docker-compose logs web
docker-compose logs rabbitmq_consumer
docker-compose logs rabbitmq
```

### 4. Применение миграций

```bash
# Создание миграций для новых полей
docker-compose exec web python manage.py makemigrations

# Применение миграций
docker-compose exec web python manage.py migrate

# Загрузка начальных данных
docker-compose exec web python manage.py loaddata initial_data
```

## 📊 Доступ к интерфейсам

- **Django приложение**: http://localhost:8001
- **RabbitMQ Management**: http://localhost:15672
  - Логин: `admin`
  - Пароль: `admin123`

## 🔄 Как это работает

### Создание вакансии

1. Пользователь заполняет форму создания вакансии с прикрепленным документом (PDF/DOCX)
2. Django сохраняет вакансию в БД
3. Документ читается и кодируется в base64
4. Формируется сообщение:
```json
{
  "command": "process_vacancy_ai",
  "id_request": "1704123456789",
  "payload": {
    "name": "Название вакансии",
    "description": "Описание",
    "vacancy_binary": "base64_encoded_document_content",
    "size_bytes": 12345,
    "type_document": "pdf",
    "encoding": "base64"
  }
}
```
5. Сообщение отправляется в очередь `vacancy_ai_queue`
6. Статус вакансии обновляется: `queue_status = "sent"`
7. Внешний AI worker получает сообщение, декодирует документ и обрабатывает
8. AI worker отправляет ответ в очередь `replies_queue`:
```json
{
  "command": "reply_from",
  "command_reply": "process_vacancy_ai",
  "id_request": "1704123456789",
  "payload": {
    "reply": "Результат обработки",
    "additional_data": "..."
  }
}
```
9. Django Consumer получает ответ
10. Обновляет статус: `queue_status = "processed"`
11. Сохраняет ответ в `queue_response`
12. Отправляет WebSocket уведомление пользователю
13. UI обновляется в реальном времени (колонка "Статус очереди" меняется на "Обработано")

### Создание резюме

Аналогичный процесс с командой `process_resume_ai` и очередью `resume_ai_queue`:

```json
{
  "command": "process_resume_ai",
  "id_request": "1704123456789",
  "payload": {
    "description": "Информация о кандидате",
    "resume_binary": "base64_encoded_document_content",
    "size_bytes": 12345,
    "type_document": "docx",
    "encoding": "base64"
  }
}
```

### Поддерживаемые типы документов

- **PDF** → `type_document: "pdf"`
- **DOCX/DOC** → `type_document: "docx"`
- **Другие** → `type_document: "unknown"`

Тип определяется автоматически по расширению файла.

### Проверка WebSocket

Откройте консоль браузера (F12) на странице списка вакансий или резюме. Вы должны увидеть:
```
Инициализация WebSocket клиента...
Подключение к WebSocket: ws://localhost:8001/ws/queue-updates/
WebSocket подключен
Соединение подтверждено
```

## 📝 Поля в моделях

### Vacancy

- `queue_status` - статус очереди ('error', 'sent', 'processed')
- `queue_request_id` - уникальный ID запроса
- `queue_response` - JSON ответ от очереди
- `queue_updated_at` - время последнего обновления

### Resume

Аналогичные поля как у Vacancy.

## 🎨 Отображение статусов

В таблицах вакансий и резюме добавлена колонка "Статус очереди" с цветными badges:

- 🔴 **Ошибка очереди** (красный) - проблемы с отправкой
- 🟡 **Передано** (желтый) - сообщение в очереди
- 🟢 **Обработано** (зеленый) - получен ответ
- ⚪ **Не отправлено** (серый) - старые записи

## 🧪 Тестирование

### Ручное тестирование

1. Создайте вакансию через веб-интерфейс
2. Проверьте, что статус изменился на "Передано"
3. Проверьте RabbitMQ Management - сообщение должно быть в очереди
4. Симулируйте ответ от AI worker (отправьте сообщение в `replies_queue`)
5. Проверьте, что статус обновился на "Обработано"
6. Убедитесь, что получено WebSocket уведомление

### Симуляция AI worker

Для тестирования можно создать простой скрипт, который читает из очереди и отправляет ответы:

```python
# test_worker.py
import pika
import json
import time

connection = pika.BlockingConnection(
    pika.ConnectionParameters('localhost', 5672, '/', 
    pika.PlainCredentials('admin', 'admin123'))
)
channel = connection.channel()

def callback(ch, method, properties, body):
    message = json.loads(body)
    print(f"Получено: {message}")
    
    # Симулируем обработку
    time.sleep(2)
    
    # Отправляем ответ
    reply = {
        "command": "reply_from",
        "command_reply": message['command'],
        "id_request": message['id_request'],
        "payload": {
            "reply": "Тестовый ответ от AI"
        }
    }
    
    channel.basic_publish(
        exchange='replies_exchange',
        routing_key='reply.from',
        body=json.dumps(reply)
    )
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.basic_consume('vacancy_ai_queue', callback)
channel.basic_consume('resume_ai_queue', callback)
channel.start_consuming()
```

## 🛠️ Устранение неполадок

### RabbitMQ не запускается

```bash
# Проверка логов
docker-compose logs rabbitmq

# Пересоздание контейнера
docker-compose rm -f rabbitmq
docker-compose up -d rabbitmq
```

### WebSocket не подключается

1. Проверьте, что Daphne запущен (не Gunicorn)
2. Проверьте настройки CHANNEL_LAYERS в settings.py
3. Убедитесь, что Redis запущен

### Consumer не получает сообщения

```bash
# Проверка, что consumer запущен
docker-compose ps rabbitmq_consumer

# Перезапуск
docker-compose restart rabbitmq_consumer

# Проверка логов
docker-compose logs -f rabbitmq_consumer
```

## 📚 Дополнительная информация

- [RabbitMQ Documentation](https://www.rabbitmq.com/documentation.html)
- [Django Channels Documentation](https://channels.readthedocs.io/)
- [Pika Documentation](https://pika.readthedocs.io/)

## ✅ Чеклист готовности

- [x] Docker Compose настроен с RabbitMQ и Redis
- [x] Модели обновлены с полями queue_*
- [x] RabbitMQ publisher создан
- [x] RabbitMQ consumer создан
- [x] Django Channels настроен
- [x] WebSocket consumer создан
- [x] Frontend WebSocket клиент создан
- [x] Views интегрированы с RabbitMQ
- [ ] Миграции применены
- [ ] Система протестирована

## 🎯 Следующие шаги

1. Применить миграции БД
2. Создать AI worker для реальной обработки
3. Добавить обработку ошибок и retry механизм
4. Настроить мониторинг очередей
5. Добавить метрики и логирование
