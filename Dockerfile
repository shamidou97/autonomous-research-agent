FROM python:3.9

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/

# --- NEW LINE BELOW ---
# This tells Python to look for modules in the /app folder
ENV PYTHONPATH=/app

# Default command (can be overridden by docker-compose)
CMD ["python", "src/main.py"]