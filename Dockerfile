# Stage 1: Build
FROM python:3.11-slim as builder

WORKDIR /app
COPY pyproject.toml .
COPY src/ src/
RUN pip install --no-cache-dir .

# Stage 2: Final
FROM python:3.11-slim

WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . .

# Set environment
ENV PYTHONUNBUFFERED=1
ENV DATA_DIR="/app/data"
ENV PYTHONPATH="/app/src"

# Create data directory
RUN mkdir -p /app/data

# Default command
ENTRYPOINT ["python", "-m", "app.cli"]
CMD ["--help"]
