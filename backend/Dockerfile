FROM python:3.14-slim 

ENV PYTHONDONTWRITEBYTECODE=1

ENV PYTHONUNBUFFERED=1 

WORKDIR /app 

COPY requirements.txt ./ 

RUN pip install -r requirements.txt 

COPY . . 

RUN mkdir -p /app/logs /app/uploads/images /app/uploads/dog_creation /app/private_uploads/licenses


EXPOSE 8000 

CMD ["sh", "-c", "if [ \"$ENABLE_STARTUP_MIGRATIONS\" = \"true\" ]; then alembic upgrade head; fi; exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
