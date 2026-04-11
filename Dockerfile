FROM python:3.14.3-slim

WORKDIR /app

COPY . .

RUN pip install pandas pyarrow sqlalchemy psycopg[binary]

ENTRYPOINT ["python", "src/pipeline.py"]