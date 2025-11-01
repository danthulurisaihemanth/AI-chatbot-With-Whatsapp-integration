FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System deps (optional for some drivers)
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . /app

ENV FLASK_ENV=production \
    PORT=5000

EXPOSE 5000

CMD ["gunicorn", "app:create_app()", "--workers", "3", "--threads", "4", "--bind", "0.0.0.0:5000"]


