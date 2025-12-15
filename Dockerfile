FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install build deps (if any) and pip
RUN python -m pip install --upgrade pip

# Copy dependency manifests first to leverage Docker cache
COPY requirements.txt pyproject.toml ./

# Install runtime dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Expose nothing by default; run the bot
CMD ["python", "bot.py"]
