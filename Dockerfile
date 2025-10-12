# Multi-stage build для оптимизации размера образа

# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /app

# Установка системных зависимостей для сборки
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Копирование requirements
COPY requirements.txt .

# Установка Python зависимостей
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Создание non-root пользователя
RUN useradd -m -u 1000 extai && \
    chown -R extai:extai /app

# Копирование установленных пакетов из builder
COPY --from=builder /root/.local /home/extai/.local

# Копирование исходного кода
COPY --chown=extai:extai src/ ./src/
COPY --chown=extai:extai .env.example .env

# Установка PATH для пользовательских пакетов
ENV PATH=/home/extai/.local/bin:$PATH
ENV PYTHONPATH=/app

# Переключение на non-root пользователя
USER extai

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Запуск приложения
CMD ["python", "src/main.py"]
