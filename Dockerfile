FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt requirements-snowflake.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-snowflake.txt
COPY app ./app
COPY static ./static
COPY data ./data
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
