# Use a slim Python image for the orchestrator
FROM python:3.12-slim

# Install basic system dependencies for networking and tool execution
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Upgrade pip and install service-specific requirements
# These include crewai, redis, and python-dotenv [cite: 1]
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the orchestration logic and shared utilities
COPY . .

# Ensure the shared workspace directory exists for path referencing 
RUN mkdir -p workspace

# Start the CrewAI Master Orchestrator [cite: 3]
CMD ["python", "main.py"]