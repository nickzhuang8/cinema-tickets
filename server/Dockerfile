FROM python:3.12-slim

WORKDIR /app

# Install dependencies first (cached layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Flask needs to listen on 0.0.0.0 (not just localhost)
# Otherwise Docker can't reach it from outside the container
EXPOSE 5000

CMD ["python", "run.py"]
