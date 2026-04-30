FROM python:3.12-slim

WORKDIR /app

# Copy requirements trước để cache layer
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ code
COPY . .

# Mở port Flask
EXPOSE 5000

CMD ["python", "local_server.py"]