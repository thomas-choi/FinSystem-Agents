# Dockerfile
# Use Python 3.11 for MetaGPT compatibility
FROM python:3.11-slim
# 1. Install system dependencies (now including git)
RUN apt-get update && apt-get install -y \
    curl \
    git \
    gnupg \
    unzip \
    && curl -sL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# Install mermaid-cli globally
RUN npm install -g @mermaid-js/mermaid-cli

WORKDIR /app
# Update pip and install dependencies
RUN pip install --upgrade pip && \
    pip install --no-cache-dir faiss-cpu>=1.8.0
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Change this: Copy local folder content into the container's /app
COPY metagpt_engine.py . 
CMD ["python", "metagpt_engine.py"]