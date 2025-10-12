# Интеграция RabbitMQ в систему управления ролями

Необходимо написать программу на python (extAI), эта программ получает данные из RabbitMQ, обрабатывает их и отправляет обратно в RabbitMQ.


### 1. Подготовка окружения

Убедитесь, что файл `.env` содержит настройки RabbitMQ:

```bash
# RabbitMQ Settings
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=admin123
RABBITMQ_VHOST=/

# Имена очередей
QUEUE_VACANCY_AI = vacancy_ai_queue
QUEUE_RESUME_AI = resume_ai_queue
QUEUE_AI = ai_queue
QUEUE_REPLIES = replies_queue

# Имена exchange
EXCHANGE_MAIN = main_exchange
EXCHANGE_REPLIES = replies_exchange

# Routing keys
ROUTING_KEY_VACANCY = vacancy.process
ROUTING_KEY_RESUME = resume.process
ROUTING_KEY_REPLY = reply.from

# Таймауты
CONNECTION_TIMEOUT = 10
HEARTBEAT = 600

```



- **RabbitMQ Management**: http://localhost:15672
  - Логин: `admin`
  - Пароль: `admin123`


Система получает данные из очереди `vacancy_ai_queue` и отправляет ответы в очередь `replies_queue`.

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
8. extAI отправляет ответ в очередь `replies_queue`:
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
### Поддерживаемые типы документов в "type_document"

- **PDF** → `type_document: "pdf"`
- **DOCX/DOC** → `type_document: "docx"`
- **Другие** → `type_document: "unknown"`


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
Нужно еще добавить
### Выполнение общих команд
Есть еще процесс общих команд `process_ai` и очередью `ai_queue` (для различных команд, внутри "payload" должны быть различные ключи):
```json
{
  "command": "process_ai",
  "id_request": "1704123456789",
  "payload": {
    "description": "Какой-то текст",
  }
}
```

### Поддерживаемые типы документов

- **PDF** → `type_document: "pdf"`
- **DOCX/DOC** → `type_document: "docx"`
- **Другие** → `type_document: "unknown"`

Необходимо реализовать этот механизм в extAI. Учитывать:
- возможность легкого добавления новых типов документов
- возможность легкого добавления новых команд
- логирование
- скорректируй .env
- подготовь .env.example
- программа может получать большое число команд которые могут выполняться длительное время и это не должно блокировать работу программы (получение и выдачу других команд)
- запускать программу в контейнере Docker 
- запускать программ локально со всеми зависимостями (подготовить launch.json для vs code с конфигуквциями для запуска в Docker и локально)
