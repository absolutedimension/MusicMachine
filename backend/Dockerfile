# Dockerfile for Audio Generation on Vast.ai GPU instances
# Uses PyTorch CUDA base image for GPU support
FROM pytorch/pytorch:2.1.0-cuda12.1-cudnn8-runtime

# Prevent interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

# Update and install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip \
    python3-dev \
    git \
    openssh-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /root

# Install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy application code
COPY audio_generator.py .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV CUDA_VISIBLE_DEVICES=0

# Default command (can be overridden)
CMD ["python3", "audio_generator.py"]


