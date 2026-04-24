# ION-Logic Dockerfile
# Neural Ion-Kinetic Intelligence for Electrochemical Flow Prediction

FROM python:3.11-slim

LABEL maintainer="Samir Baladi <gitdeeper@gmail.com>"
LABEL description="ION-Logic: Physics-Informed AI for Ion Transport Dynamics"
LABEL version="1.0.0"
LABEL doi="10.5281/zenodo.19702569"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Install the package
RUN pip install --no-cache-dir -e .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV ION_LOGIC_LOG_LEVEL=INFO

# Command
ENTRYPOINT ["python", "bin/compute_lfi.py"]
CMD ["--help"]
