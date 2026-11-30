
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY data.csv process_data.py ./

CMD ["python", "process_data.py"]
