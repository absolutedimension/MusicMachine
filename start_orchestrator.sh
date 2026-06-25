#!/bin/bash
# Quick start script - installs minimal deps and starts orchestrator

cd /home/dk-audio-machine/audio-pipeline/backend

# Install system packages (requires sudo - user will be prompted)
echo "Installing system packages..."
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv

# Create and activate venv
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Ensure config files exist
if [ ! -f vastai.config ]; then
    echo "VASTAI_API_KEY=your_key_here" > vastai.config
    echo "⚠️  Created vastai.config - please update with your actual API key"
fi

if [ ! -f vast_generated_key ]; then
    ssh-keygen -t rsa -b 4096 -f vast_generated_key -N '' -q
    echo "✅ Generated SSH key for Vast.ai"
fi

# Start orchestrator
echo "Starting orchestrator..."
source venv/bin/activate
nohup python3 orchestrator_server.py > orchestrator.log 2>&1 &
echo $! > orchestrator.pid

sleep 2
if ps -p $(cat orchestrator.pid) > /dev/null 2>&1; then
    echo "✅ Orchestrator started (PID: $(cat orchestrator.pid))"
    echo "📋 Logs: tail -f orchestrator.log"
    echo "🌐 API: http://localhost:8080/api/status"
else
    echo "❌ Failed to start - check orchestrator.log"
    cat orchestrator.log
fi


