# Use a lightweight Python environment.
FROM python:3.13-slim

# Configure Python execution.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/data/opentrace.db

# Define the application working directory.
WORKDIR /app

# Install application dependencies.
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Create an unprivileged application user.
RUN useradd --create-home opentrace \
    && mkdir -p /data \
    && chown opentrace:opentrace /data

# Copy the application source code.
COPY app/ ./app/

# Run the application without administrative privileges.
USER opentrace

# Document the application port.
EXPOSE 8000

# Start the FastAPI application.
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]