FROM python:3.10-slim

WORKDIR /e-commerce

# Optimize build layer caching for faster CI runs
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Overridden dynamically at runtime by the K8s deployment spec manifests
CMD ["python3", "app.py"]
