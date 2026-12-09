FROM python:3.11-slim-bookworm

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 libpangoft2-1.0-0 libpangocairo-1.0-0 \
    libcairo2 libcairo-gobject2 libgdk-pixbuf-2.0-0 \
    libffi-dev shared-mime-info fonts-liberation fonts-dejavu-core \
    libjpeg62-turbo-dev libpng-dev libwebp-dev zlib1g-dev \
    libpq-dev gcc curl \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x /app/docker-entrypoint.sh
RUN DJANGO_SETTINGS_MODULE=core.settings python manage.py collectstatic --noinput

ENTRYPOINT ["/app/docker-entrypoint.sh"]
