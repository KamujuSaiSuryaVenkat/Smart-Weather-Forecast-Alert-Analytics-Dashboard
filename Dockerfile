FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --only-binary=:all: -r requirements.txt gunicorn==23.0.0

COPY . .

ENV OPENWEATHER_API_KEY=""
ENV DEFAULT_CITY="New Delhi"
ENV UPDATE_INTERVAL_MINUTES="1"

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "--worker-class", "sync", "--timeout", "60", "app:server"]
