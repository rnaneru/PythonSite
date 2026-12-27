# Backend (FastAPI). Контекст сборки — корень проекта (app/ лежит в корне).
FROM python:3.13-slim

# Системные зависимости: WeasyPrint (pango/cairo/gdk-pixbuf/libffi) + шрифты для кириллицы в PDF.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libcairo2 \
    libgdk-pixbuf-2.0-0 \
    libffi8 \
    fontconfig \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Зависимости отдельным слоем — кэшируется при неизменном requirements.txt.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app
COPY ./migrations ./migrations
COPY ./scripts ./scripts

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

# Миграции идемпотентны (IF NOT EXISTS): индексы + роли применяются при каждом старте.
CMD ["sh", "-c", "python scripts/create_indexes.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
