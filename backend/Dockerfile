FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirement.txt ./
RUN pip install --no-cache-dir -r requirement.txt gunicorn==27.0.1 psycopg2-binary==2.9.13
COPY . .
RUN groupadd --gid 10001 portal && useradd --uid 10001 --gid portal --no-create-home portal \
    && mkdir -p instance uploads && chown -R portal:portal /app
USER portal
EXPOSE 5000
CMD ["sh", "-c", "alembic upgrade head && exec gunicorn --bind 0.0.0.0:5000 --workers 1 --threads 4 --timeout 60 --access-logfile - app:app"]



